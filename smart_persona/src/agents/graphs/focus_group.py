from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
import random
import asyncio

from langchain_community.llms import Replicate
from ...core.persona import Persona, InteractionStyle
from ...services.persona_manager import PersonaManager
from ...config.settings import settings

class FocusGroupState(BaseModel):
    """State for multi-agent focus group"""
    session_id: str

    # Participants
    persona_ids: List[str]
    personas: Dict[str, Persona] = {}

    # Discussion structure
    questions: List[str]
    current_question_idx: int = 0

    # Current round
    speaking_order: List[str] = []
    current_speaker_idx: int = 0
    round_responses: List[dict] = []

    # Full transcript
    transcript: List[dict] = []

    # Facilitator state
    should_probe: bool = False
    probe_question: str = ""

    # Metadata
    started_at: datetime = Field(default_factory=datetime.utcnow)

class FocusGroupResult(BaseModel):
    session_id: str
    transcript: List[dict]
    participants: List[str]
    questions_asked: int
    total_responses: int
    duration_minutes: float

class FocusGroupGraph:
    """
    Multi-agent focus group simulation.
    """

    def __init__(
        self,
        persona_manager: PersonaManager,
    ):
        self.persona_manager = persona_manager

        # LLM for orchestration and responses
        self.llm = Replicate(
            model="meta/meta-llama-3-70b-instruct",
            model_kwargs={"temperature": 0.7, "max_length": 500},
            replicate_api_token=settings.REPLICATE_API_TOKEN
        )

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(FocusGroupState)

        # Nodes
        workflow.add_node("load_personas", self.load_personas_node)
        workflow.add_node("pose_question", self.pose_question_node)
        workflow.add_node("determine_order", self.determine_speaking_order_node)
        workflow.add_node("get_response", self.get_persona_response_node)
        workflow.add_node("check_probe", self.check_if_should_probe_node)
        workflow.add_node("probe", self.facilitator_probe_node)
        workflow.add_node("next_question", self.advance_to_next_question_node)

        # Entry
        workflow.set_entry_point("load_personas")

        # Flow
        workflow.add_edge("load_personas", "pose_question")
        workflow.add_edge("pose_question", "determine_order")
        workflow.add_edge("determine_order", "get_response")

        # After each response, check if more speakers
        workflow.add_conditional_edges(
            "get_response",
            self._more_speakers,
            {
                "yes": "get_response",
                "no": "check_probe"
            }
        )

        # After round, maybe probe
        workflow.add_conditional_edges(
            "check_probe",
            self._should_probe,
            {
                "probe": "probe",
                "continue": "next_question"
            }
        )

        workflow.add_edge("probe", "determine_order")  # Another round after probe

        # After next_question, check if more questions
        workflow.add_conditional_edges(
            "next_question",
            self._more_questions,
            {
                "yes": "pose_question",
                "no": END
            }
        )

        return workflow.compile()

    async def load_personas_node(self, state: FocusGroupState) -> FocusGroupState:
        """Load all persona details"""
        for pid in state.persona_ids:
            # In a real app, we'd fetch in parallel or batch
            persona = await self.persona_manager.get(pid)
            state.personas[pid] = persona
        return state

    async def pose_question_node(self, state: FocusGroupState) -> FocusGroupState:
        """Facilitator poses the current question"""
        question = state.questions[state.current_question_idx]

        state.transcript.append({
            "speaker": "Facilitator",
            "type": "question",
            "content": question,
            "timestamp": datetime.utcnow().isoformat()
        })

        state.round_responses = []
        return state

    async def determine_speaking_order_node(self, state: FocusGroupState) -> FocusGroupState:
        """Determine speaking order based on personality"""

        # Score each persona by extraversion + randomness
        scores = []
        for pid, persona in state.personas.items():
            extraversion = persona.ocean.extraversion
            # Add randomness (±20 points)
            noise = random.uniform(-20, 20)
            scores.append((pid, extraversion + noise))

        # Sort by score (highest extraversion speaks first)
        scores.sort(key=lambda x: x[1], reverse=True)

        state.speaking_order = [pid for pid, _ in scores]
        state.current_speaker_idx = 0

        return state

    async def get_persona_response_node(self, state: FocusGroupState) -> FocusGroupState:
        """Get response from current speaker"""

        speaker_id = state.speaking_order[state.current_speaker_idx]
        speaker = state.personas[speaker_id]

        # Build group context prompt
        current_question = state.questions[state.current_question_idx]
        if state.should_probe:
            current_question = state.probe_question

        # Get interaction style
        style = speaker.ocean.interaction_style

        # Build prompt with group dynamics
        prompt = self._build_group_response_prompt(
            persona=speaker,
            question=current_question,
            previous_responses=state.round_responses,
            style=style
        )

        response = await asyncio.to_thread(self.llm.invoke, prompt)
        response_text = response.strip()

        # Simple stance classification (could be LLM based)
        stance = "neutral"

        response_record = {
            "speaker": speaker.name,
            "speaker_id": speaker_id,
            "type": "response",
            "content": response_text,
            "stance": stance,
            "timestamp": datetime.utcnow().isoformat()
        }

        state.round_responses.append(response_record)
        state.transcript.append(response_record)

        state.current_speaker_idx += 1
        return state

    async def check_if_should_probe_node(self, state: FocusGroupState) -> FocusGroupState:
        """Decide if facilitator should probe deeper"""

        # Simplified logic for MVP
        # Probe if responses are very short on average
        responses = state.round_responses
        if not responses:
            state.should_probe = False
            return state

        avg_length = sum(len(r["content"]) for r in responses) / len(responses)
        too_short = avg_length < 50

        # Only probe once per question to avoid loops
        if too_short and not state.should_probe:
            state.should_probe = True

            # Generate probe question
            probe_prompt = f"""
            You are a focus group facilitator. The group just responded to:
            "{state.questions[state.current_question_idx]}"

            Responses were brief. Generate a follow-up probe question to get more details.
            One sentence only.
            """
            probe = await asyncio.to_thread(self.llm.invoke, probe_prompt)
            state.probe_question = probe.strip()

            state.transcript.append({
                "speaker": "Facilitator",
                "type": "probe",
                "content": state.probe_question,
                "timestamp": datetime.utcnow().isoformat()
            })
        else:
            state.should_probe = False

        return state

    async def facilitator_probe_node(self, state: FocusGroupState) -> FocusGroupState:
        """Reset for probe round"""
        state.round_responses = []
        return state

    async def advance_to_next_question_node(self, state: FocusGroupState) -> FocusGroupState:
        """Move to next question"""
        state.current_question_idx += 1
        state.should_probe = False
        state.probe_question = ""
        return state

    def _build_group_response_prompt(
        self,
        persona: Persona,
        question: str,
        previous_responses: List[dict],
        style: InteractionStyle
    ) -> str:
        """Build prompt for group response"""

        # Format previous responses
        prev_text = ""
        if previous_responses:
            prev_lines = [
                f"- {r['speaker']}: \"{r['content']}\""
                for r in previous_responses
            ]
            prev_text = "What others have said:\n" + "\n".join(prev_lines)

        return f"""
You are {persona.name} in a focus group discussion.

YOUR PROFILE:
{persona.get_core_context()[:800]}

YOUR INTERACTION STYLE:
Speaking Eagerness: {style.speaking_eagerness}
Agreeableness: {style.agreeableness_tendency}
Novelty Seeking: {style.novelty_seeking}

FACILITATOR'S QUESTION:
{question}

{prev_text}

Respond naturally as you would in a focus group (2-3 sentences).
{"You may agree, disagree, or build on what others said." if previous_responses else "You're speaking first."}
Stay true to your personality and background.
"""

    def _more_speakers(self, state: FocusGroupState) -> str:
        if state.current_speaker_idx < len(state.speaking_order):
            return "yes"
        return "no"

    def _should_probe(self, state: FocusGroupState) -> str:
        return "probe" if state.should_probe else "continue"

    def _more_questions(self, state: FocusGroupState) -> str:
        if state.current_question_idx < len(state.questions):
            return "yes"
        return "no"

    async def run(
        self,
        session_id: str,
        persona_ids: List[str],
        questions: List[str]
    ) -> FocusGroupResult:
        """Run focus group session"""

        initial_state = FocusGroupState(
            session_id=session_id,
            persona_ids=persona_ids,
            questions=questions
        )

        final_state = await self.graph.ainvoke(initial_state)

        return FocusGroupResult(
            session_id=session_id,
            transcript=final_state["transcript"],
            participants=[p.name for p in final_state["personas"].values()],
            questions_asked=len(final_state["questions"]),
            total_responses=len([t for t in final_state["transcript"] if t["type"] == "response"]),
            duration_minutes=(datetime.utcnow() - final_state["started_at"]).seconds / 60
        )
