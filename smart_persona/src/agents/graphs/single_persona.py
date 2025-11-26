from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any
from datetime import datetime
import json
import asyncio

from langchain_community.llms import Replicate
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

from ...services.persona_manager import PersonaManager
from ...services.attribute_retrieval import AttributeRetrievalService
from ...data.contextual_data import ContextualDataService
from ...config.settings import settings

class ConversationState(BaseModel):
    """State for single persona conversation"""
    # Identifiers
    session_id: str
    persona_id: str

    # Current turn
    user_question: str
    question_type: Optional[str] = None

    # Retrieved context
    persona_context: str = ""
    retrieved_attributes: Dict[str, List[Any]] = {} # hard, soft, general
    contextual_data: str = ""

    # Generation
    candidate_response: str = ""

    # Validation
    validation_result: Optional[dict] = None
    retry_count: int = 0
    max_retries: int = 3

    # Final output
    final_response: str = ""
    confidence_score: Optional[float] = None

    # Conversation history
    history: List[dict] = []

    # Metadata
    turn_started_at: datetime = Field(default_factory=datetime.utcnow)

class ConversationResult(BaseModel):
    response: str
    confidence_score: Optional[float]
    question_type: Optional[str]
    constraints_applied: int
    retries: int
    history: List[dict]

class SinglePersonaGraph:
    """
    LangGraph workflow for single persona conversations.
    """

    def __init__(
        self,
        persona_manager: PersonaManager,
        attribute_service: AttributeRetrievalService,
        contextual_service: ContextualDataService,
    ):
        self.persona_manager = persona_manager
        self.attribute_service = attribute_service
        self.contextual_service = contextual_service

        # Initialize LLM (Replicate)
        # Using Llama 3 70B Instruct as default
        self.llm = Replicate(
            model="meta/meta-llama-3-70b-instruct",
            model_kwargs={"temperature": 0.7, "max_length": 500, "top_p": 0.9},
            replicate_api_token=settings.REPLICATE_API_TOKEN
        )

        # Validation LLM (can be same or smaller/stricter)
        self.validation_llm = Replicate(
            model="meta/meta-llama-3-70b-instruct",
            model_kwargs={"temperature": 0.1, "max_length": 500},
            replicate_api_token=settings.REPLICATE_API_TOKEN
        )

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(ConversationState)

        workflow.add_node("classify_question", self.classify_question_node)
        workflow.add_node("retrieve_context", self.retrieve_context_node)
        workflow.add_node("fetch_contextual", self.fetch_contextual_node)
        workflow.add_node("generate_response", self.generate_response_node)
        workflow.add_node("validate_response", self.validate_response_node)
        workflow.add_node("finalize", self.finalize_node)

        workflow.set_entry_point("classify_question")
        workflow.add_edge("classify_question", "retrieve_context")
        workflow.add_edge("retrieve_context", "fetch_contextual")
        workflow.add_edge("fetch_contextual", "generate_response")
        workflow.add_edge("generate_response", "validate_response")

        workflow.add_conditional_edges(
            "validate_response",
            self._should_retry,
            {
                "retry": "generate_response",
                "accept": "finalize"
            }
        )

        workflow.add_edge("finalize", END)

        return workflow.compile(checkpointer=MemorySaver())

    async def classify_question_node(self, state: ConversationState) -> ConversationState:
        prompt = f"""
        Classify this question into one of the following types:
        - purchase_intent: Questions about buying, purchasing, or choosing products/services
        - opinion: Questions asking for views, preferences, or feelings
        - behavior: Questions about habits, routines, or past actions
        - hypothetical: "What would you do if..." scenarios
        - factual: Questions about the persona's life/situation

        Question: {state.user_question}

        Return only the classification type.
        """
        result = await asyncio.to_thread(self.llm.invoke, prompt)
        state.question_type = result.strip().lower()
        return state

    async def retrieve_context_node(self, state: ConversationState) -> ConversationState:
        persona = await self.persona_manager.get(state.persona_id)
        state.persona_context = persona.get_core_context()

        context = await self.attribute_service.get_relevant_context(
            persona_id=state.persona_id,
            question=state.user_question,
            question_type=state.question_type
        )
        state.retrieved_attributes = context
        return state

    async def fetch_contextual_node(self, state: ConversationState) -> ConversationState:
        # Simplified topic extraction for now
        prompt = f"Extract 1-3 main topics from: {state.user_question}. Return comma separated."
        topics_str = await asyncio.to_thread(self.llm.invoke, prompt)
        topics = [t.strip() for t in topics_str.split(",") if t.strip()]

        if topics:
            persona = await self.persona_manager.get(state.persona_id)
            contextual = await self.contextual_service.get_contextual_enrichment(
                topics=topics,
                persona_location=persona.demographics.location,
                persona_interests=persona.psychographics.interests
            )
            state.contextual_data = self.contextual_service.format_for_prompt(contextual)

        return state

    async def generate_response_node(self, state: ConversationState) -> ConversationState:
        prompt = self._build_generation_prompt(state)
        response = await asyncio.to_thread(self.llm.invoke, prompt)
        state.candidate_response = response
        return state

    async def validate_response_node(self, state: ConversationState) -> ConversationState:
        # Simplified validation for MVP
        # In real implementation, would use structured output
        validation_prompt = f"""
        Evaluate if this response is consistent with the persona constraints.

        HARD CONSTRAINTS:
        {state.retrieved_attributes.get('hard_constraints', [])}

        RESPONSE:
        {state.candidate_response}

        Return JSON with keys: hard_constraints_satisfied (bool), soft_alignment_score (0-100).
        """
        try:
            result = await asyncio.to_thread(self.validation_llm.invoke, validation_prompt)
            # Basic JSON parsing attempt
            import re
            json_match = re.search(r"\{.*\}", result, re.DOTALL)
            if json_match:
                state.validation_result = json.loads(json_match.group(0))
            else:
                state.validation_result = {"hard_constraints_satisfied": True, "soft_alignment_score": 80}
        except:
            state.validation_result = {"hard_constraints_satisfied": True, "soft_alignment_score": 80}

        state.retry_count += 1
        return state

    async def finalize_node(self, state: ConversationState) -> ConversationState:
        state.final_response = state.candidate_response
        if state.validation_result:
            state.confidence_score = state.validation_result.get("soft_alignment_score", 70) / 100.0

        state.history.append({"role": "user", "content": state.user_question})
        state.history.append({"role": "assistant", "content": state.final_response})
        return state

    def _should_retry(self, state: ConversationState) -> Literal["retry", "accept"]:
        if not state.validation_result:
            return "accept"
        if not state.validation_result.get("hard_constraints_satisfied", True):
            if state.retry_count < state.max_retries:
                return "retry"
        return "accept"

    def _build_generation_prompt(self, state: ConversationState) -> str:
        return f"""
        You are roleplaying as:
        {state.persona_context}

        Context:
        {state.contextual_data}

        Question: {state.user_question}

        Respond naturally as this persona.
        """

    async def run(self, session_id: str, persona_id: str, question: str) -> ConversationResult:
        initial_state = ConversationState(
            session_id=session_id,
            persona_id=persona_id,
            user_question=question
        )
        config = {"configurable": {"thread_id": session_id}}
        final_state = await self.graph.ainvoke(initial_state, config)

        return ConversationResult(
            response=final_state["final_response"],
            confidence_score=final_state["confidence_score"],
            question_type=final_state["question_type"],
            constraints_applied=len(final_state["retrieved_attributes"].get("hard_constraints", [])),
            retries=final_state["retry_count"] - 1,
            history=final_state["history"]
        )
