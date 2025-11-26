# Architecture Guide

## System Overview

Smart Persona is a multi-layered system that combines RAG, LLM agents, and personality modeling to generate realistic synthetic consumer research data.

## High-Level Architecture

```mermaid
graph TB
    subgraph "API Layer"
        A[FastAPI Routes]
    end

    subgraph "Agent Layer"
        B[SinglePersonaGraph]
        C[FocusGroupGraph]
    end

    subgraph "Service Layer"
        D[PersonaManager]
        E[AttributeRetrievalService]
        F[CalibrationService]
        G[InsightExtractor]
    end

    subgraph "Data Layer"
        H[AttributeStore]
        I[ContextualDataService]
        J[HistoricalStudyDB]
    end

    subgraph "External Services"
        K[Qdrant Vector DB]
        L[Replicate LLM]
        M[OpenAI Embeddings]
        N[Google Trends]
    end

    A --> B
    A --> C
    A --> F
    B --> D
    B --> E
    B --> I
    C --> D
    E --> H
    H --> K
    H --> M
    B --> L
    C --> L
    F --> L
    I --> N
    F --> J
```

## Component Breakdown

### 1. Core Domain Models

**Location:** `src/core/`

- **Persona**: Demographics, psychographics, OCEAN scores
- **Attributes**: Structured persona attributes with relevance domains
- **Constraints**: Hard/soft rules for response validation
- **OCEAN**: Big Five personality model implementation

**Key Design Decision:** Pydantic models for validation and serialization.

### 2. Data Layer

**Location:** `src/data/`

#### AttributeStore
- **Purpose:** RAG-based attribute retrieval from Qdrant
- **Key Methods:**
  - `index_persona_attributes()`: Embed and store attributes
  - `retrieve_relevant_attributes()`: Semantic search with filtering
  - `get_hard_constraints()`: Fetch mandatory rules

**Technical Details:**
- Uses cosine similarity with score threshold 0.65
- Filters by `relevance_domains` (e.g., "purchase_intent")
- Deterministic point IDs via hashing

#### ContextualDataService
- **Purpose:** Real-time context injection
- **Data Sources:**
  - Google Trends: Topic popularity over time
  - News API: Recent headlines
- **Caching:** TTL cache (1 hour) to reduce API calls

#### HistoricalStudyDatabase
- **Purpose:** Ground truth data for calibration
- **Current Implementation:** Mock in-memory store
- **Production:** Would connect to SQL database

### 3. Agent Layer (LangGraph)

**Location:** `src/agents/graphs/`

#### SinglePersonaGraph

**Workflow:**
```mermaid
graph LR
    A[classify_question] --> B[retrieve_context]
    B --> C[fetch_contextual]
    C --> D[generate_response]
    D --> E[validate_response]
    E -->|fail| D
    E -->|pass| F[finalize]
```

**State Management:**
- Uses `ConversationState` Pydantic model
- Checkpointing via `MemorySaver`
- Retry logic (max 3 attempts)

#### FocusGroupGraph

**Workflow:**
```mermaid
graph LR
    A[load_personas] --> B[pose_question]
    B --> C[determine_order]
    C --> D[get_response]
    D -->|more speakers| D
    D -->|done| E[check_probe]
    E -->|probe| C
    E -->|continue| F[next_question]
    F -->|more Qs| B
    F -->|done| G[END]
```

**Group Dynamics:**
- Speaking order: Extraversion + random noise
- Interaction style: Derived from OCEAN scores
- Facilitator probing: Triggered if responses too short

### 4. Service Layer

**Location:** `src/services/`

- **PersonaManager:** CRUD for personas (in-memory)
- **AttributeRetrievalService:** Business logic wrapper for AttributeStore
- **CalibrationService:** Orchestrates synthetic vs. human comparison
- **MetricsService:** Similarity and consistency calculations
- **ReportingService:** Generates calibration reports
- **InsightExtractor:** LLM-based transcript analysis

### 5. API Layer

**Location:** `src/api/`

**FastAPI Routes:**
- `/conversations/ask`
- `/focus-groups/run`
- `/calibration/run`
- `/health`

**Dependency Injection:** Functions like `get_persona_manager()` for service instantiation.

## Data Flow Examples

### Single Conversation Flow

1. User sends question → `POST /conversations/ask`
2. API calls `SinglePersonaGraph.run()`
3. Graph classifies question type via LLM
4. Graph retrieves relevant attributes from Qdrant
5. Graph fetches contextual data (trends, news)
6. Graph generates response via Replicate LLM
7. Graph validates against hard/soft constraints
8. API returns response + metadata

### Focus Group Flow

1. User provides persona IDs + questions
2. Graph loads all personas
3. For each question:
   - Determine speaking order (extraversion-based)
   - Each persona responds (with awareness of previous speakers)
   - Facilitator checks if probing needed
4. Insight extraction via LLM
5. Return transcript + summary + insights

### Calibration Flow

1. User specifies study ID + persona IDs
2. Service fetches historical study (questions + human stats)
3. For each question:
   - Run all personas through SinglePersonaGraph
   - Collect synthetic responses
4. MetricsService compares semantic similarity
5. Generate calibration report
6. Return scores + detailed breakdown

## Design Patterns

### 1. RAG Pattern
- Embed persona attributes at index time
- Retrieve top-k relevant attributes at query time
- Inject into prompt context

### 2. Agent Pattern (LangGraph)
- State machines for complex workflows
- Conditional routing based on validation
- Checkpointing for conversation history

### 3. Strategy Pattern
- Different interaction styles based on OCEAN
- Pluggable LLM backends (Replicate, OpenAI)

## Scalability Considerations

### Current Limitations
- In-memory persona storage (not persistent)
- Sequential focus group responses (slow for large groups)
- Single LLM provider

### Future Improvements
- Database persistence (PostgreSQL)
- Parallel persona responses with batching
- Multiple LLM backends with fallbacks
- Redis caching for frequently accessed data
- Horizontal scaling with load balancer

## Monitoring & Observability

- **LangSmith:** Full agent workflow tracing
- **Logs:** Structured logging (TODO: implement)
- **Metrics:** Response times, token usage (TODO: implement)

## Security

**Current:** Development mode, no authentication
**Production TODO:**
- API key authentication
- Rate limiting
- Input validation & sanitization
- PII detection in responses
