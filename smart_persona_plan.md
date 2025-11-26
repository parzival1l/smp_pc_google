# Smart Persona: Technical Implementation Plan

## Executive Summary

Smart Persona is an AI-driven synthetic consumer research platform that creates virtual personas for qualitative market research. This plan outlines the architecture, components, and implementation strategy for building a production-ready system.

**Core Value Proposition**: Replace slow, expensive focus groups with AI-generated personas that can be interviewed at scale, while maintaining honesty about limitations through calibration and confidence scoring.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         SMART PERSONA SYSTEM ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌────────────────────────────────────────────────────────────────────────────┐ │
│  │                           DATA LAYER                                        │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │  Synthetic   │  │   Vector DB  │  │  Real-Time   │  │  Historical  │   │ │
│  │  │  Population  │  │  (Qdrant)    │  │  Context     │  │  Calibration │   │ │
│  │  │  Generator   │  │              │  │  (Trends)    │  │  Data        │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────────┘ │
│                                         │                                        │
│                                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────────────┐ │
│  │                          CORE SERVICES                                      │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │   Persona    │  │  Attribute   │  │  Constraint  │  │  Contextual  │   │ │
│  │  │   Manager    │  │  Retrieval   │  │  Engine      │  │  Enrichment  │   │ │
│  │  │   Service    │  │  Service     │  │              │  │  Service     │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────────┘ │
│                                         │                                        │
│                                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────────────┐ │
│  │                         AGENT LAYER (LangGraph)                             │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │ Orchestrator │  │  Response    │  │  Validation  │  │  Focus Group │   │ │
│  │  │    Agent     │  │  Generation  │  │    Agent     │  │  Coordinator │   │ │
│  │  │              │  │    Agent     │  │              │  │              │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────────┘ │
│                                         │                                        │
│                                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────────────┐ │
│  │                        EVALUATION & CALIBRATION                             │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │ │
│  │  │   Fidelity   │  │ Consistency  │  │  Calibration │  │   Business   │   │ │
│  │  │   Checker    │  │   Checker    │  │   Pipeline   │  │   Outcome    │   │ │
│  │  │              │  │              │  │              │  │   Tracker    │   │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────────────┘ │
│                                         │                                        │
│                                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────────────┐ │
│  │                              API LAYER                                      │ │
│  │                          FastAPI + WebSocket                                │ │
│  └────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
smart_persona/
├── pyproject.toml
├── README.md
├── docker-compose.yml
├── Dockerfile
│
├── src/
│   ├── __init__.py
│   │
│   ├── core/                          # Core domain models
│   │   ├── __init__.py
│   │   ├── persona.py                 # Persona data models
│   │   ├── attributes.py              # Attribute schemas
│   │   ├── constraints.py             # Constraint types
│   │   └── ocean.py                   # OCEAN personality model
│   │
│   ├── data/                          # Data layer
│   │   ├── __init__.py
│   │   ├── synthetic_generator.py     # Synthetic population generation
│   │   ├── attribute_store.py         # Vector DB operations
│   │   ├── contextual_data.py         # Google Trends integration
│   │   └── historical_store.py        # Calibration data storage
│   │
│   ├── services/                      # Business logic services
│   │   ├── __init__.py
│   │   ├── persona_manager.py         # CRUD for personas
│   │   ├── attribute_retrieval.py     # Semantic attribute retrieval
│   │   ├── constraint_engine.py       # Hard/soft constraint management
│   │   └── contextual_enrichment.py   # Real-time context injection
│   │
│   ├── agents/                        # LangGraph agents
│   │   ├── __init__.py
│   │   ├── orchestrator.py            # Main conversation orchestrator
│   │   ├── response_agent.py          # Persona response generation
│   │   ├── validation_agent.py        # Constraint validation
│   │   ├── focus_group.py             # Multi-agent focus group
│   │   └── graphs/
│   │       ├── __init__.py
│   │       ├── single_persona.py      # Single persona conversation graph
│   │       └── focus_group.py         # Focus group graph
│   │
│   ├── evaluation/                    # Evaluation & calibration
│   │   ├── __init__.py
│   │   ├── fidelity.py                # Persona fidelity scoring
│   │   ├── consistency.py             # Response consistency checks
│   │   ├── calibration.py             # Historical validation pipeline
│   │   ├── confidence.py              # Confidence score generation
│   │   └── outcome_tracker.py         # Business outcome tracking
│   │
│   ├── api/                           # FastAPI routes
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI app
│   │   ├── routes/
│   │   │   ├── personas.py            # Persona CRUD endpoints
│   │   │   ├── conversations.py       # Conversation endpoints
│   │   │   ├── focus_groups.py        # Focus group endpoints
│   │   │   └── evaluation.py          # Evaluation endpoints
│   │   └── websocket/
│   │       └── conversation.py        # Real-time conversation WS
│   │
│   └── config/                        # Configuration
│       ├── __init__.py
│       ├── settings.py                # Pydantic settings
│       └── prompts/                   # Prompt templates
│           ├── persona_system.py
│           ├── validation.py
│           └── focus_group.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── evaluation/                    # Evaluation test suites
│
└── scripts/
    ├── seed_attributes.py             # Seed attribute database
    ├── run_calibration.py             # Run calibration pipeline
    └── generate_confidence_report.py  # Generate confidence scores
```

---

## Phase 1: Core Data Layer

### 1.1 Persona Data Models

```python
# src/core/persona.py

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from enum import Enum
from datetime import datetime

class OceanScores(BaseModel):
    """Big Five personality traits (0-100 scale)"""
    openness: int = Field(ge=0, le=100, description="Openness to experience")
    conscientiousness: int = Field(ge=0, le=100)
    extraversion: int = Field(ge=0, le=100)
    agreeableness: int = Field(ge=0, le=100)
    neuroticism: int = Field(ge=0, le=100)
    
    @property
    def interaction_style(self) -> "InteractionStyle":
        """Derive interaction tendencies from OCEAN scores"""
        return InteractionStyle(
            speaking_eagerness=self.extraversion / 100,
            agreeableness_tendency="agreeable" if self.agreeableness > 70 
                                   else "contrarian" if self.agreeableness < 40 
                                   else "neutral",
            novelty_seeking=self.openness / 100,
            emotional_stability=1 - (self.neuroticism / 100)
        )

class Demographics(BaseModel):
    """Core demographic attributes"""
    age: int
    gender: str
    location: str
    region: str
    country: str = "Canada"
    income_bracket: str
    education_level: str
    employment_status: str
    occupation: Optional[str] = None
    household_size: int = 1
    marital_status: str
    has_children: bool = False
    num_children: int = 0
    language_primary: str = "English"
    language_secondary: Optional[str] = None

class Psychographics(BaseModel):
    """Psychological and behavioral attributes"""
    values: List[str]                    # e.g., ["family", "financial_security"]
    interests: List[str]                 # e.g., ["technology", "home_improvement"]
    lifestyle: str                       # e.g., "suburban_family"
    media_consumption: Dict[str, str]    # e.g., {"news": "online", "entertainment": "streaming"}
    shopping_behavior: str               # e.g., "price_conscious_researcher"
    brand_affinity: List[str]            # e.g., ["Apple", "Costco"]
    decision_style: str                  # e.g., "analytical", "impulsive", "social_proof"
    risk_tolerance: str                  # e.g., "low", "medium", "high"
    tech_savviness: str                  # e.g., "early_adopter", "mainstream", "laggard"

class Persona(BaseModel):
    """Complete persona definition"""
    id: str
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Core attributes (always in context)
    demographics: Demographics
    psychographics: Psychographics
    ocean: OceanScores
    
    # Identity summary (for quick reference)
    identity_summary: str  # e.g., "42-year-old IT professional, amateur handyman"
    
    # Extended attributes (retrieved as needed)
    extended_attribute_ids: List[str] = []
    
    # Metadata
    synthetic_source: str = "smart_persona_v1"
    confidence_score: Optional[float] = None
    
    def get_core_context(self, max_tokens: int = 500) -> str:
        """Generate core persona context for prompts"""
        return f"""
Name: {self.name}
Profile: {self.identity_summary}

Demographics:
- Age: {self.demographics.age}, {self.demographics.gender}
- Location: {self.demographics.location}, {self.demographics.region}
- Occupation: {self.demographics.occupation}
- Income: {self.demographics.income_bracket}
- Education: {self.demographics.education_level}
- Household: {self.demographics.marital_status}, {self.demographics.household_size} people

Personality (OCEAN):
- Openness: {self.ocean.openness}/100 ({"high" if self.ocean.openness > 60 else "low"})
- Conscientiousness: {self.ocean.conscientiousness}/100
- Extraversion: {self.ocean.extraversion}/100 ({"outgoing" if self.ocean.extraversion > 60 else "reserved"})
- Agreeableness: {self.ocean.agreeableness}/100 ({"cooperative" if self.ocean.agreeableness > 60 else "challenging"})
- Neuroticism: {self.ocean.neuroticism}/100

Values: {", ".join(self.psychographics.values)}
Interests: {", ".join(self.psychographics.interests)}
Decision Style: {self.psychographics.decision_style}
Risk Tolerance: {self.psychographics.risk_tolerance}
"""
```

### 1.2 Attribute Storage & Retrieval

```python
# src/data/attribute_store.py

from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams, Distance, PointStruct, 
    Filter, FieldCondition, MatchValue
)
from typing import List, Optional
import hashlib

class AttributeStore:
    """
    Vector database for persona attributes.
    Enables semantic retrieval of relevant attributes based on questions.
    """
    
    COLLECTION_NAME = "persona_attributes"
    EMBEDDING_DIM = 1536  # OpenAI ada-002
    
    def __init__(
        self, 
        qdrant_client: QdrantClient,
        embedding_model: EmbeddingModel
    ):
        self.client = qdrant_client
        self.embedder = embedding_model
        self._ensure_collection()
        
    def _ensure_collection(self):
        """Create collection if not exists"""
        collections = self.client.get_collections().collections
        if self.COLLECTION_NAME not in [c.name for c in collections]:
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self.EMBEDDING_DIM,
                    distance=Distance.COSINE
                )
            )
    
    async def index_persona_attributes(
        self, 
        persona_id: str, 
        attributes: List[Attribute]
    ):
        """Index all attributes for a persona"""
        points = []
        for attr in attributes:
            # Create searchable text from attribute
            searchable_text = f"{attr.category}: {attr.name} = {attr.value}. {attr.description}"
            embedding = await self.embedder.embed(searchable_text)
            
            point_id = self._generate_point_id(persona_id, attr.id)
            points.append(PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "persona_id": persona_id,
                    "attribute_id": attr.id,
                    "category": attr.category,
                    "name": attr.name,
                    "value": attr.value,
                    "constraint_type": attr.constraint_type,  # "hard" or "soft"
                    "description": attr.description,
                    "relevance_domains": attr.relevance_domains  # e.g., ["purchase", "opinion"]
                }
            ))
        
        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points
        )
    
    async def retrieve_relevant_attributes(
        self,
        persona_id: str,
        question: str,
        question_type: Optional[str] = None,
        limit: int = 20,
        score_threshold: float = 0.65
    ) -> List[RetrievedAttribute]:
        """
        Retrieve attributes relevant to the question.
        
        Args:
            persona_id: The persona to retrieve attributes for
            question: The question being asked
            question_type: Optional filter (e.g., "purchase_intent", "opinion")
            limit: Max attributes to return
            score_threshold: Minimum similarity score
        """
        question_embedding = await self.embedder.embed(question)
        
        # Build filter
        must_conditions = [
            FieldCondition(key="persona_id", match=MatchValue(value=persona_id))
        ]
        if question_type:
            must_conditions.append(
                FieldCondition(
                    key="relevance_domains", 
                    match=MatchValue(value=question_type)
                )
            )
        
        results = self.client.search(
            collection_name=self.COLLECTION_NAME,
            query_vector=question_embedding,
            query_filter=Filter(must=must_conditions),
            limit=limit,
            score_threshold=score_threshold
        )
        
        return [
            RetrievedAttribute(
                attribute_id=r.payload["attribute_id"],
                category=r.payload["category"],
                name=r.payload["name"],
                value=r.payload["value"],
                constraint_type=r.payload["constraint_type"],
                relevance_score=r.score
            )
            for r in results
        ]
    
    async def get_hard_constraints(
        self,
        persona_id: str,
        question_type: str
    ) -> List[Constraint]:
        """Get hard constraints that must be respected"""
        results = self.client.scroll(
            collection_name=self.COLLECTION_NAME,
            scroll_filter=Filter(must=[
                FieldCondition(key="persona_id", match=MatchValue(value=persona_id)),
                FieldCondition(key="constraint_type", match=MatchValue(value="hard")),
                FieldCondition(key="relevance_domains", match=MatchValue(value=question_type))
            ]),
            limit=100
        )
        
        return [
            Constraint(
                attribute=r.payload["name"],
                type="hard",
                value=r.payload["value"],
                description=r.payload["description"]
            )
            for r in results[0]
        ]
    
    def _generate_point_id(self, persona_id: str, attribute_id: str) -> str:
        """Generate deterministic point ID"""
        combined = f"{persona_id}:{attribute_id}"
        return hashlib.md5(combined.encode()).hexdigest()
```

### 1.3 Real-Time Contextual Data

```python
# src/data/contextual_data.py

from pytrends.request import TrendReq
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio
import aiohttp
from cachetools import TTLCache

class ContextualDataService:
    """
    Fetches real-time contextual data (trends, news) relevant to persona and question.
    """
    
    def __init__(
        self,
        news_api_key: str,
        cache_ttl: int = 3600  # 1 hour cache
    ):
        self.trends = TrendReq(hl='en-CA', tz=360)
        self.news_api_key = news_api_key
        self.cache = TTLCache(maxsize=1000, ttl=cache_ttl)
        
    async def get_contextual_enrichment(
        self,
        topics: List[str],
        persona_location: str,
        persona_interests: List[str]
    ) -> ContextualData:
        """
        Fetch relevant contextual data for persona response generation.
        """
        cache_key = f"{':'.join(sorted(topics))}:{persona_location}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Parallel fetch
        trends_task = self._get_trends(topics, persona_location)
        news_task = self._get_news(topics, persona_location)
        
        trends_data, news_data = await asyncio.gather(
            trends_task, 
            news_task,
            return_exceptions=True
        )
        
        # Handle failures gracefully
        if isinstance(trends_data, Exception):
            trends_data = TrendsData(topics=topics, interest_over_time={}, error=str(trends_data))
        if isinstance(news_data, Exception):
            news_data = NewsData(headlines=[], error=str(news_data))
        
        # Filter news by persona interests
        filtered_news = self._filter_by_interests(news_data.headlines, persona_interests)
        
        result = ContextualData(
            trends=trends_data,
            news=NewsData(headlines=filtered_news[:5]),
            fetched_at=datetime.utcnow()
        )
        
        self.cache[cache_key] = result
        return result
    
    async def _get_trends(
        self, 
        topics: List[str], 
        location: str
    ) -> TrendsData:
        """Fetch Google Trends data"""
        # Map location to geo code
        geo = self._location_to_geo(location)
        
        # Run in executor (pytrends is synchronous)
        loop = asyncio.get_event_loop()
        
        def fetch_trends():
            self.trends.build_payload(
                topics[:5],  # Max 5 topics
                cat=0,
                timeframe='now 7-d',
                geo=geo
            )
            interest = self.trends.interest_over_time()
            return interest.to_dict() if not interest.empty else {}
        
        interest_data = await loop.run_in_executor(None, fetch_trends)
        
        return TrendsData(
            topics=topics,
            interest_over_time=interest_data,
            geo=geo
        )
    
    async def _get_news(
        self, 
        topics: List[str],
        location: str
    ) -> NewsData:
        """Fetch relevant news headlines"""
        country = self._location_to_country_code(location)
        query = " OR ".join(topics[:3])
        
        async with aiohttp.ClientSession() as session:
            url = "https://newsapi.org/v2/top-headlines"
            params = {
                "q": query,
                "country": country,
                "apiKey": self.news_api_key,
                "pageSize": 10
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    headlines = [
                        NewsHeadline(
                            title=article["title"],
                            source=article["source"]["name"],
                            published_at=article["publishedAt"],
                            description=article.get("description", "")
                        )
                        for article in data.get("articles", [])
                    ]
                    return NewsData(headlines=headlines)
                else:
                    return NewsData(headlines=[], error=f"API error: {response.status}")
    
    def _filter_by_interests(
        self, 
        headlines: List[NewsHeadline],
        interests: List[str]
    ) -> List[NewsHeadline]:
        """Filter news by persona interests"""
        interest_keywords = set()
        for interest in interests:
            interest_keywords.update(interest.lower().split("_"))
        
        scored = []
        for headline in headlines:
            text = f"{headline.title} {headline.description}".lower()
            score = sum(1 for kw in interest_keywords if kw in text)
            if score > 0:
                scored.append((score, headline))
        
        scored.sort(key=lambda x: x[0], reverse=True)
        return [h for _, h in scored]
    
    def format_for_prompt(self, data: ContextualData) -> str:
        """Format contextual data for inclusion in prompt"""
        sections = []
        
        if data.trends and data.trends.interest_over_time:
            trending = []
            for topic, values in data.trends.interest_over_time.items():
                if topic != 'isPartial':
                    recent = list(values.values())[-7:]  # Last 7 days
                    if recent:
                        trend = "↑" if recent[-1] > recent[0] else "↓" if recent[-1] < recent[0] else "→"
                        trending.append(f"- {topic}: {trend}")
            if trending:
                sections.append("Current Trends:\n" + "\n".join(trending))
        
        if data.news and data.news.headlines:
            news_items = [f"- {h.title} ({h.source})" for h in data.news.headlines[:3]]
            sections.append("Recent Headlines:\n" + "\n".join(news_items))
        
        return "\n\n".join(sections) if sections else ""
    
    def _location_to_geo(self, location: str) -> str:
        """Map location to Google Trends geo code"""
        mapping = {
            "ontario": "CA-ON",
            "quebec": "CA-QC",
            "british columbia": "CA-BC",
            "alberta": "CA-AB",
            "canada": "CA"
        }
        return mapping.get(location.lower(), "CA")
    
    def _location_to_country_code(self, location: str) -> str:
        """Map location to news API country code"""
        # Simplified - expand as needed
        return "ca"
```

---

## Phase 2: Agent Layer (LangGraph)

### 2.1 Single Persona Conversation Graph

```python
# src/agents/graphs/single_persona.py

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

class ConversationState(BaseModel):
    """State for single persona conversation"""
    # Identifiers
    session_id: str
    persona_id: str
    
    # Current turn
    user_question: str
    question_type: Optional[str] = None  # Classified question type
    
    # Retrieved context
    persona_context: str = ""           # Core persona description
    retrieved_attributes: List[dict] = []
    hard_constraints: List[dict] = []
    soft_constraints: List[dict] = []
    contextual_data: str = ""           # Trends, news
    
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


class SinglePersonaGraph:
    """
    LangGraph workflow for single persona conversations.
    
    Flow:
    1. Classify question type
    2. Retrieve relevant attributes
    3. Fetch contextual data
    4. Generate response
    5. Validate against constraints
    6. Retry or accept
    """
    
    def __init__(
        self,
        persona_manager: PersonaManager,
        attribute_store: AttributeStore,
        contextual_service: ContextualDataService,
        llm: BaseChatModel,
        validation_llm: BaseChatModel
    ):
        self.persona_manager = persona_manager
        self.attribute_store = attribute_store
        self.contextual_service = contextual_service
        self.llm = llm
        self.validation_llm = validation_llm
        
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """Construct the conversation graph"""
        
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("classify_question", self.classify_question_node)
        workflow.add_node("retrieve_context", self.retrieve_context_node)
        workflow.add_node("fetch_contextual", self.fetch_contextual_node)
        workflow.add_node("generate_response", self.generate_response_node)
        workflow.add_node("validate_response", self.validate_response_node)
        workflow.add_node("finalize", self.finalize_node)
        
        # Define edges
        workflow.set_entry_point("classify_question")
        workflow.add_edge("classify_question", "retrieve_context")
        workflow.add_edge("retrieve_context", "fetch_contextual")
        workflow.add_edge("fetch_contextual", "generate_response")
        workflow.add_edge("generate_response", "validate_response")
        
        # Conditional edge: retry or finalize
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
        """Classify the question type for targeted retrieval"""
        
        classification_prompt = f"""
        Classify this question into one of the following types:
        - purchase_intent: Questions about buying, purchasing, or choosing products/services
        - opinion: Questions asking for views, preferences, or feelings
        - behavior: Questions about habits, routines, or past actions
        - hypothetical: "What would you do if..." scenarios
        - factual: Questions about the persona's life/situation
        
        Question: {state.user_question}
        
        Return only the classification type.
        """
        
        result = await self.llm.ainvoke(classification_prompt)
        state.question_type = result.content.strip().lower()
        return state
    
    async def retrieve_context_node(self, state: ConversationState) -> ConversationState:
        """Retrieve persona context and relevant attributes"""
        
        # Get core persona
        persona = await self.persona_manager.get(state.persona_id)
        state.persona_context = persona.get_core_context()
        
        # Get hard constraints
        hard = await self.attribute_store.get_hard_constraints(
            persona_id=state.persona_id,
            question_type=state.question_type
        )
        state.hard_constraints = [c.model_dump() for c in hard]
        
        # Retrieve semantically relevant attributes
        relevant = await self.attribute_store.retrieve_relevant_attributes(
            persona_id=state.persona_id,
            question=state.user_question,
            question_type=state.question_type,
            limit=15
        )
        
        # Separate into hard and soft
        for attr in relevant:
            if attr.constraint_type == "hard":
                if attr.attribute_id not in [c["attribute"] for c in state.hard_constraints]:
                    state.hard_constraints.append(attr.model_dump())
            else:
                state.soft_constraints.append(attr.model_dump())
        
        state.retrieved_attributes = [a.model_dump() for a in relevant]
        return state
    
    async def fetch_contextual_node(self, state: ConversationState) -> ConversationState:
        """Fetch real-time contextual data if relevant"""
        
        # Extract topics from question
        topics = await self._extract_topics(state.user_question)
        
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
        """Generate persona response"""
        
        # Build prompt
        prompt = self._build_generation_prompt(state)
        
        # Generate
        response = await self.llm.ainvoke(prompt)
        state.candidate_response = response.content
        
        return state
    
    async def validate_response_node(self, state: ConversationState) -> ConversationState:
        """Validate response against constraints"""
        
        validation_prompt = f"""
        Evaluate if this response is consistent with the persona constraints.
        
        HARD CONSTRAINTS (must ALL be satisfied):
        {self._format_constraints(state.hard_constraints)}
        
        SOFT CONSTRAINTS (preferences, not required):
        {self._format_constraints(state.soft_constraints)}
        
        PERSONA CONTEXT:
        {state.persona_context[:500]}
        
        QUESTION:
        {state.user_question}
        
        RESPONSE TO VALIDATE:
        {state.candidate_response}
        
        Evaluate and return JSON:
        {{
            "hard_constraints_satisfied": true/false,
            "violations": ["list any hard constraint violations"],
            "soft_alignment_score": 0-100,
            "persona_consistency_score": 0-100,
            "feedback": "specific guidance if regeneration needed"
        }}
        """
        
        result = await self.validation_llm.ainvoke(
            validation_prompt,
            response_format={"type": "json_object"}
        )
        
        state.validation_result = json.loads(result.content)
        state.retry_count += 1
        
        return state
    
    async def finalize_node(self, state: ConversationState) -> ConversationState:
        """Finalize the response"""
        
        state.final_response = state.candidate_response
        
        # Calculate confidence score
        if state.validation_result:
            soft_score = state.validation_result.get("soft_alignment_score", 70)
            persona_score = state.validation_result.get("persona_consistency_score", 70)
            state.confidence_score = (soft_score + persona_score) / 200
        
        # Add to history
        state.history.append({
            "role": "user",
            "content": state.user_question
        })
        state.history.append({
            "role": "assistant",
            "content": state.final_response,
            "confidence": state.confidence_score
        })
        
        return state
    
    def _should_retry(self, state: ConversationState) -> Literal["retry", "accept"]:
        """Decide whether to retry generation"""
        
        if not state.validation_result:
            return "accept"
        
        # Always retry if hard constraints violated (up to max)
        if not state.validation_result.get("hard_constraints_satisfied", True):
            if state.retry_count < state.max_retries:
                return "retry"
        
        # Accept if good enough or max retries reached
        soft_score = state.validation_result.get("soft_alignment_score", 0)
        if soft_score >= 70 or state.retry_count >= state.max_retries:
            return "accept"
        
        return "retry"
    
    def _build_generation_prompt(self, state: ConversationState) -> str:
        """Build the generation prompt"""
        
        feedback_section = ""
        if state.validation_result and state.retry_count > 1:
            feedback_section = f"""
IMPORTANT - Previous response failed validation:
{state.validation_result.get('feedback', 'No specific feedback')}

Please address these issues in your response.
"""
        
        return f"""
You are roleplaying as a specific persona in a market research conversation.

{state.persona_context}

HARD CONSTRAINTS (you MUST follow these):
{self._format_constraints(state.hard_constraints)}

PREFERENCES (follow when natural):
{self._format_constraints(state.soft_constraints)}

{f"CURRENT CONTEXT:{chr(10)}{state.contextual_data}" if state.contextual_data else ""}

CONVERSATION HISTORY:
{self._format_history(state.history)}

CURRENT QUESTION:
{state.user_question}

{feedback_section}

Respond naturally as this persona would. Keep response to 2-4 sentences.
Be specific and authentic to the persona's background and personality.
"""
    
    def _format_constraints(self, constraints: List[dict]) -> str:
        """Format constraints for prompt"""
        if not constraints:
            return "None specified"
        
        lines = []
        for c in constraints:
            name = c.get("name", c.get("attribute", "Unknown"))
            value = c.get("value", "")
            lines.append(f"- {name}: {value}")
        return "\n".join(lines)
    
    def _format_history(self, history: List[dict]) -> str:
        """Format conversation history"""
        if not history:
            return "No previous conversation"
        
        lines = []
        for msg in history[-6:]:  # Last 3 turns
            role = "Interviewer" if msg["role"] == "user" else "You"
            lines.append(f"{role}: {msg['content']}")
        return "\n".join(lines)
    
    async def _extract_topics(self, question: str) -> List[str]:
        """Extract topics from question for contextual search"""
        prompt = f"""
        Extract 1-3 main topics from this question that would be relevant 
        for searching current trends or news. Return as comma-separated list.
        
        Question: {question}
        
        Topics (or "none" if not relevant):
        """
        result = await self.llm.ainvoke(prompt)
        topics_str = result.content.strip()
        
        if topics_str.lower() == "none":
            return []
        
        return [t.strip() for t in topics_str.split(",")]
    
    async def run(
        self, 
        session_id: str,
        persona_id: str, 
        question: str,
        history: List[dict] = None
    ) -> ConversationResult:
        """Run the conversation graph"""
        
        initial_state = ConversationState(
            session_id=session_id,
            persona_id=persona_id,
            user_question=question,
            history=history or []
        )
        
        config = {"configurable": {"thread_id": session_id}}
        final_state = await self.graph.ainvoke(initial_state, config)
        
        return ConversationResult(
            response=final_state["final_response"],
            confidence_score=final_state["confidence_score"],
            question_type=final_state["question_type"],
            constraints_applied=len(final_state["hard_constraints"]),
            retries=final_state["retry_count"] - 1,
            history=final_state["history"]
        )
```

### 2.2 Multi-Agent Focus Group

```python
# src/agents/graphs/focus_group.py

from langgraph.graph import StateGraph, END
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import random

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


class FocusGroupGraph:
    """
    Multi-agent focus group simulation.
    
    Models realistic group dynamics:
    - Speaking order based on personality (high-E speak first)
    - Response style based on OCEAN (agreeable vs contrarian)
    - References to other participants' responses
    - Facilitator probing for depth
    """
    
    def __init__(
        self,
        persona_manager: PersonaManager,
        single_persona_graph: SinglePersonaGraph,
        llm: BaseChatModel
    ):
        self.persona_manager = persona_manager
        self.single_persona_graph = single_persona_graph
        self.llm = llm
        
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build focus group workflow"""
        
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
        
        response = await self.llm.ainvoke(prompt)
        
        # Parse response for references to others
        response_text = response.content
        references = self._extract_references(response_text, state.personas)
        stance = self._classify_stance(response_text, state.round_responses)
        
        response_record = {
            "speaker": speaker.name,
            "speaker_id": speaker_id,
            "type": "response",
            "content": response_text,
            "references_others": references,
            "stance": stance,  # "agrees", "disagrees", "adds", "neutral"
            "timestamp": datetime.utcnow().isoformat()
        }
        
        state.round_responses.append(response_record)
        state.transcript.append(response_record)
        
        state.current_speaker_idx += 1
        return state
    
    async def check_if_should_probe_node(self, state: FocusGroupState) -> FocusGroupState:
        """Decide if facilitator should probe deeper"""
        
        # Check if responses are too shallow or too unanimous
        responses = state.round_responses
        
        # Analyze diversity
        stances = [r["stance"] for r in responses]
        all_agree = all(s == "agrees" for s in stances)
        
        # Analyze depth (simple heuristic: average length)
        avg_length = sum(len(r["content"]) for r in responses) / len(responses)
        too_short = avg_length < 100
        
        state.should_probe = all_agree or too_short
        
        if state.should_probe:
            # Generate probe question
            probe_prompt = f"""
            You are a focus group facilitator. The group just responded to:
            "{state.questions[state.current_question_idx]}"
            
            Responses were {"all in agreement" if all_agree else "brief"}.
            
            Generate a follow-up probe question to:
            {"explore disagreements or edge cases" if all_agree else "get more detailed responses"}
            
            Keep it to one sentence.
            """
            probe = await self.llm.ainvoke(probe_prompt)
            state.probe_question = probe.content
            
            state.transcript.append({
                "speaker": "Facilitator",
                "type": "probe",
                "content": state.probe_question,
                "timestamp": datetime.utcnow().isoformat()
            })
        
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
        
        # Style instructions
        style_instructions = self._get_style_instructions(style)
        
        return f"""
You are {persona.name} in a focus group discussion.

YOUR PROFILE:
{persona.get_core_context()[:800]}

YOUR INTERACTION STYLE:
{style_instructions}

FACILITATOR'S QUESTION:
{question}

{prev_text}

Respond naturally as you would in a focus group (2-3 sentences).
{"You may agree, disagree, or build on what others said." if previous_responses else "You're speaking first."}
Stay true to your personality and background.
"""
    
    def _get_style_instructions(self, style: InteractionStyle) -> str:
        """Convert interaction style to instructions"""
        
        instructions = []
        
        if style.speaking_eagerness > 0.7:
            instructions.append("You tend to speak confidently and at length.")
        elif style.speaking_eagerness < 0.4:
            instructions.append("You tend to be brief and measured in group settings.")
        
        if style.agreeableness_tendency == "agreeable":
            instructions.append("You naturally look for common ground and build on others' ideas.")
        elif style.agreeableness_tendency == "contrarian":
            instructions.append("You often play devil's advocate and point out different perspectives.")
        
        if style.novelty_seeking > 0.7:
            instructions.append("You like to introduce new angles and creative ideas.")
        
        return "\n".join(instructions) if instructions else "Respond naturally."
    
    def _more_speakers(self, state: FocusGroupState) -> str:
        """Check if more speakers in current round"""
        if state.current_speaker_idx < len(state.speaking_order):
            return "yes"
        return "no"
    
    def _should_probe(self, state: FocusGroupState) -> str:
        """Check if should probe"""
        return "probe" if state.should_probe else "continue"
    
    def _more_questions(self, state: FocusGroupState) -> str:
        """Check if more questions"""
        if state.current_question_idx < len(state.questions):
            return "yes"
        return "no"
    
    def _extract_references(
        self, 
        response: str, 
        personas: Dict[str, Persona]
    ) -> List[str]:
        """Extract references to other participants"""
        references = []
        for pid, persona in personas.items():
            if persona.name.lower() in response.lower():
                references.append(persona.name)
        return references
    
    def _classify_stance(
        self, 
        response: str,
        previous: List[dict]
    ) -> str:
        """Classify stance relative to previous responses"""
        if not previous:
            return "neutral"
        
        response_lower = response.lower()
        
        if any(phrase in response_lower for phrase in ["i agree", "exactly", "same here", "me too"]):
            return "agrees"
        if any(phrase in response_lower for phrase in ["i disagree", "actually", "but", "however", "on the other hand"]):
            return "disagrees"
        if any(phrase in response_lower for phrase in ["to add", "also", "and another", "plus"]):
            return "adds"
        
        return "neutral"
    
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
```

---

## Phase 3: Evaluation & Calibration

### 3.1 Calibration Pipeline

```python
# src/evaluation/calibration.py

from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class CalibrationStudy(BaseModel):
    """Historical study data for calibration"""
    study_id: str
    study_type: str  # "focus_group", "survey", "interview"
    conducted_at: datetime
    questions: List[dict]  # {id, text, type, topic}
    participants: List[dict]  # {id, demographics, responses}

class CalibrationResult(BaseModel):
    """Result of comparing real vs synthetic response"""
    study_id: str
    question_id: str
    question_type: str
    topic: str
    demographic_segment: str
    
    # Comparison metrics
    semantic_similarity: float
    sentiment_alignment: float
    stance_match: bool
    topic_overlap: float
    
    # Composite
    composite_score: float

class CalibrationPipeline:
    """
    Validates synthetic personas against historical real data.
    Generates confidence scores by segment/question type.
    """
    
    def __init__(
        self,
        smart_persona_service: SmartPersonaService,
        embedding_model: EmbeddingModel,
        sentiment_analyzer: SentimentAnalyzer,
        historical_db: HistoricalStudyDatabase
    ):
        self.smart_persona = smart_persona_service
        self.embedder = embedding_model
        self.sentiment = sentiment_analyzer
        self.historical = historical_db
        
    async def run_calibration(
        self,
        study_ids: List[str],
        sample_size: Optional[int] = None
    ) -> CalibrationReport:
        """
        Run calibration against historical studies.
        
        Args:
            study_ids: List of historical study IDs to calibrate against
            sample_size: Optional limit on comparisons per study
        """
        results = []
        
        for study_id in study_ids:
            study = await self.historical.get_study(study_id)
            study_results = await self._calibrate_study(study, sample_size)
            results.extend(study_results)
        
        return self._generate_report(results)
    
    async def _calibrate_study(
        self,
        study: CalibrationStudy,
        sample_size: Optional[int]
    ) -> List[CalibrationResult]:
        """Calibrate against a single study"""
        
        results = []
        
        # Sample if needed
        participants = study.participants
        if sample_size and len(participants) > sample_size:
            participants = random.sample(participants, sample_size)
        
        for participant in participants:
            # Create matching synthetic persona
            synthetic_id = await self._create_matching_persona(participant)
            
            for question in study.questions:
                # Get real response
                real_response = self._get_participant_response(
                    participant, 
                    question["id"]
                )
                
                if not real_response:
                    continue
                
                # Get synthetic response
                synthetic_result = await self.smart_persona.ask(
                    persona_id=synthetic_id,
                    question=question["text"]
                )
                synthetic_response = synthetic_result.response
                
                # Compare
                comparison = await self._compare_responses(
                    real=real_response,
                    synthetic=synthetic_response,
                    question=question
                )
                
                results.append(CalibrationResult(
                    study_id=study.study_id,
                    question_id=question["id"],
                    question_type=question["type"],
                    topic=question.get("topic", "general"),
                    demographic_segment=self._get_segment(participant),
                    **comparison
                ))
            
            # Cleanup synthetic persona
            await self.smart_persona.delete_persona(synthetic_id)
        
        return results
    
    async def _compare_responses(
        self,
        real: str,
        synthetic: str,
        question: dict
    ) -> Dict:
        """Compare real and synthetic responses"""
        
        # 1. Semantic similarity
        real_emb = await self.embedder.embed(real)
        synth_emb = await self.embedder.embed(synthetic)
        semantic_sim = float(cosine_similarity([real_emb], [synth_emb])[0][0])
        
        # 2. Sentiment alignment
        real_sent = await self.sentiment.analyze(real)
        synth_sent = await self.sentiment.analyze(synthetic)
        sentiment_diff = abs(real_sent.score - synth_sent.score)
        sentiment_alignment = 1 - min(sentiment_diff, 1)  # 0-1 scale
        
        # 3. Stance match
        real_stance = await self._extract_stance(real, question.get("subject", ""))
        synth_stance = await self._extract_stance(synthetic, question.get("subject", ""))
        stance_match = real_stance == synth_stance
        
        # 4. Topic overlap
        real_topics = await self._extract_topics(real)
        synth_topics = await self._extract_topics(synthetic)
        if real_topics or synth_topics:
            overlap = len(real_topics & synth_topics) / len(real_topics | synth_topics)
        else:
            overlap = 1.0
        
        # Composite score (weighted average)
        composite = (
            semantic_sim * 0.4 +
            sentiment_alignment * 0.2 +
            (1.0 if stance_match else 0.0) * 0.25 +
            overlap * 0.15
        )
        
        return {
            "semantic_similarity": semantic_sim,
            "sentiment_alignment": sentiment_alignment,
            "stance_match": stance_match,
            "topic_overlap": overlap,
            "composite_score": composite
        }
    
    def _generate_report(
        self,
        results: List[CalibrationResult]
    ) -> CalibrationReport:
        """Generate calibration report with confidence scores"""
        
        df = pd.DataFrame([r.model_dump() for r in results])
        
        # Overall accuracy
        overall_accuracy = df["composite_score"].mean()
        
        # By question type
        by_question_type = df.groupby("question_type")["composite_score"].agg([
            ("accuracy", "mean"),
            ("count", "count"),
            ("std", "std")
        ]).to_dict("index")
        
        # By demographic segment
        by_segment = df.groupby("demographic_segment")["composite_score"].agg([
            ("accuracy", "mean"),
            ("count", "count"),
            ("std", "std")
        ]).to_dict("index")
        
        # By topic
        by_topic = df.groupby("topic")["composite_score"].agg([
            ("accuracy", "mean"),
            ("count", "count"),
            ("std", "std")
        ]).to_dict("index")
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            by_question_type, 
            by_segment, 
            by_topic
        )
        
        return CalibrationReport(
            generated_at=datetime.utcnow(),
            sample_size=len(results),
            overall_accuracy=overall_accuracy,
            by_question_type=by_question_type,
            by_demographic_segment=by_segment,
            by_topic=by_topic,
            recommendations=recommendations,
            raw_results=results
        )
    
    def _generate_recommendations(
        self,
        by_question_type: Dict,
        by_segment: Dict,
        by_topic: Dict
    ) -> List[str]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        # Question type recommendations
        for qtype, stats in by_question_type.items():
            acc = stats["accuracy"]
            if acc >= 0.75:
                recommendations.append(
                    f"✓ High confidence for {qtype} questions ({acc:.0%})"
                )
            elif acc < 0.60:
                recommendations.append(
                    f"✗ Low confidence for {qtype} questions ({acc:.0%}) - validate with real research"
                )
        
        # Segment recommendations
        for segment, stats in by_segment.items():
            acc = stats["accuracy"]
            if acc < 0.60:
                recommendations.append(
                    f"⚠ Poor accuracy for {segment} segment ({acc:.0%}) - consider additional data sources"
                )
        
        # Topic recommendations
        high_acc_topics = [t for t, s in by_topic.items() if s["accuracy"] >= 0.75]
        low_acc_topics = [t for t, s in by_topic.items() if s["accuracy"] < 0.60]
        
        if high_acc_topics:
            recommendations.append(
                f"✓ Strong topics: {', '.join(high_acc_topics)}"
            )
        if low_acc_topics:
            recommendations.append(
                f"✗ Weak topics: {', '.join(low_acc_topics)}"
            )
        
        return recommendations
    
    async def _create_matching_persona(self, participant: dict) -> str:
        """Create synthetic persona matching real participant demographics"""
        
        persona = await self.smart_persona.create_persona(
            demographics=participant.get("demographics", {}),
            psychographics=participant.get("psychographics"),
            name=f"Calibration_{participant['id']}"
        )
        return persona.id
    
    def _get_participant_response(
        self, 
        participant: dict, 
        question_id: str
    ) -> Optional[str]:
        """Extract participant's response to a question"""
        responses = participant.get("responses", {})
        return responses.get(question_id)
    
    def _get_segment(self, participant: dict) -> str:
        """Generate demographic segment label"""
        demo = participant.get("demographics", {})
        age = demo.get("age", 0)
        
        age_group = (
            "18-34" if age < 35 else
            "35-54" if age < 55 else
            "55+"
        )
        
        location_type = demo.get("location_type", "unknown")
        
        return f"{age_group}_{location_type}"
```

### 3.2 Confidence Score Service

```python
# src/evaluation/confidence.py

class ConfidenceScoreService:
    """
    Provides real-time confidence scores for persona responses
    based on calibration data.
    """
    
    def __init__(self, calibration_db: CalibrationDatabase):
        self.calibration_db = calibration_db
        self._cache: Dict[str, float] = {}
        
    async def get_confidence(
        self,
        question_type: str,
        demographic_segment: str,
        topic: str
    ) -> ConfidenceScore:
        """
        Get confidence score for a specific query context.
        """
        cache_key = f"{question_type}:{demographic_segment}:{topic}"
        
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # Get calibration data
        calibration = await self.calibration_db.get_latest_report()
        
        # Look up scores
        qtype_score = calibration.by_question_type.get(
            question_type, {}
        ).get("accuracy", 0.5)
        
        segment_score = calibration.by_demographic_segment.get(
            demographic_segment, {}
        ).get("accuracy", 0.5)
        
        topic_score = calibration.by_topic.get(
            topic, {}
        ).get("accuracy", 0.5)
        
        # Weighted combination
        combined = (
            qtype_score * 0.4 +
            segment_score * 0.35 +
            topic_score * 0.25
        )
        
        # Determine level
        if combined >= 0.75:
            level = "high"
            recommendation = "Insights can be used with confidence"
        elif combined >= 0.60:
            level = "medium"
            recommendation = "Consider validating key insights with real research"
        else:
            level = "low"
            recommendation = "Strong recommendation to validate with real consumers"
        
        result = ConfidenceScore(
            score=combined,
            level=level,
            components={
                "question_type": qtype_score,
                "demographic": segment_score,
                "topic": topic_score
            },
            recommendation=recommendation
        )
        
        self._cache[cache_key] = result
        return result
    
    async def refresh_cache(self):
        """Refresh cache when new calibration data available"""
        self._cache.clear()
```

---

## Phase 4: API Layer

### 4.1 FastAPI Routes

```python
# src/api/routes/conversations.py

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/conversations", tags=["conversations"])

class ConversationRequest(BaseModel):
    persona_id: str
    question: str
    session_id: Optional[str] = None
    include_confidence: bool = True

class ConversationResponse(BaseModel):
    session_id: str
    response: str
    confidence: Optional[ConfidenceScore]
    question_type: str
    metadata: dict

@router.post("/ask", response_model=ConversationResponse)
async def ask_persona(
    request: ConversationRequest,
    graph: SinglePersonaGraph = Depends(get_persona_graph),
    confidence_service: ConfidenceScoreService = Depends(get_confidence_service),
    session_service: SessionService = Depends(get_session_service)
):
    """
    Ask a question to a persona.
    """
    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())
    history = await session_service.get_history(session_id)
    
    # Run conversation
    result = await graph.run(
        session_id=session_id,
        persona_id=request.persona_id,
        question=request.question,
        history=history
    )
    
    # Get confidence if requested
    confidence = None
    if request.include_confidence:
        persona = await graph.persona_manager.get(request.persona_id)
        segment = f"{persona.demographics.age // 10 * 10}s_{persona.demographics.location}"
        
        confidence = await confidence_service.get_confidence(
            question_type=result.question_type,
            demographic_segment=segment,
            topic="general"  # Could be extracted from question
        )
    
    # Save to session
    await session_service.save_turn(session_id, result.history[-2:])
    
    return ConversationResponse(
        session_id=session_id,
        response=result.response,
        confidence=confidence,
        question_type=result.question_type,
        metadata={
            "constraints_applied": result.constraints_applied,
            "retries": result.retries,
            "response_confidence": result.confidence_score
        }
    )


# src/api/routes/focus_groups.py

router = APIRouter(prefix="/focus-groups", tags=["focus-groups"])

class FocusGroupRequest(BaseModel):
    persona_ids: List[str]
    questions: List[str]
    session_name: Optional[str] = None

class FocusGroupResponse(BaseModel):
    session_id: str
    transcript: List[dict]
    summary: str
    participant_count: int
    question_count: int
    insights: List[str]

@router.post("/run", response_model=FocusGroupResponse)
async def run_focus_group(
    request: FocusGroupRequest,
    focus_group_graph: FocusGroupGraph = Depends(get_focus_group_graph),
    insight_extractor: InsightExtractor = Depends(get_insight_extractor)
):
    """
    Run a synthetic focus group session.
    """
    if len(request.persona_ids) < 2:
        raise HTTPException(400, "Focus group requires at least 2 personas")
    if len(request.persona_ids) > 8:
        raise HTTPException(400, "Focus group limited to 8 personas")
    
    session_id = str(uuid.uuid4())
    
    # Run focus group
    result = await focus_group_graph.run(
        session_id=session_id,
        persona_ids=request.persona_ids,
        questions=request.questions
    )
    
    # Extract insights
    insights = await insight_extractor.extract(result.transcript)
    
    # Generate summary
    summary = await insight_extractor.summarize(result.transcript)
    
    return FocusGroupResponse(
        session_id=session_id,
        transcript=result.transcript,
        summary=summary,
        participant_count=len(request.persona_ids),
        question_count=len(request.questions),
        insights=insights
    )
```

---

## Implementation Timeline

### Week 1-2: Foundation
- [ ] Set up project structure and dependencies
- [ ] Implement core data models (Persona, Attributes, Constraints)
- [ ] Set up Qdrant vector database
- [ ] Implement attribute storage and retrieval

### Week 3-4: Single Persona Agent
- [ ] Build LangGraph conversation workflow
- [ ] Implement constraint retrieval and validation
- [ ] Add contextual data integration (Google Trends)
- [ ] Create FastAPI endpoints for conversations

### Week 5-6: Focus Group Agent
- [ ] Implement multi-agent orchestration
- [ ] Add OCEAN-based interaction dynamics
- [ ] Build facilitator probing logic
- [ ] Create focus group API endpoints

### Week 7-8: Evaluation & Calibration
- [ ] Build calibration pipeline
- [ ] Implement comparison metrics
- [ ] Create confidence scoring service
- [ ] Generate calibration reports

### Week 9-10: Integration & Testing
- [ ] End-to-end integration testing
- [ ] Performance optimization
- [ ] Documentation
- [ ] Demo preparation

---

## Tech Stack Summary

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Language** | Python 3.11+ | ML/AI ecosystem, team expertise |
| **API Framework** | FastAPI | Async support, OpenAPI docs |
| **Agent Framework** | LangGraph | Stateful workflows, checkpointing |
| **Vector DB** | Qdrant | Performance, filtering, managed cloud option |
| **LLM** | Gemini Pro / GPT-4 | Cost vs quality tradeoff |
| **Embedding** | text-embedding-3-small | Cost-effective, good quality |
| **Cache** | Redis | Session state, API caching |
| **Database** | PostgreSQL | Historical data, calibration results |
| **Monitoring** | LangSmith | LLM observability, debugging |
| **Deployment** | GCP Cloud Run | Mentioned in their docs, auto-scaling |

---

## Key Talking Points for Interview

1. **Attribute Retrieval**: "The 12,000 attributes work as a RAG corpus—hierarchical retrieval based on question semantics, not dumping everything in context."

2. **Constraint Validation**: "Agent-based validation loop catches persona drift. Hard constraints trigger regeneration; soft constraints influence scoring."

3. **Focus Group Dynamics**: "OCEAN scores drive realistic interaction—high-E speaks first, low-A challenges consensus. This creates variance similar to real groups."

4. **Calibration Honesty**: "The system's value depends on knowing where it works. Calibration against historical data produces confidence scores by segment/question type."

5. **Production Readiness**: "This isn't just a prompt wrapper—it's observable (LangSmith), evaluable (calibration pipeline), and scalable (stateless agents, cached context)."
