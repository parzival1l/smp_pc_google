# Smart Persona System

AI-driven synthetic consumer research platform that generates realistic persona responses using LLMs, RAG, and personality modeling.

## Overview

Smart Persona enables researchers to:
- **Generate synthetic personas** with rich demographic and psychographic profiles
- **Conduct one-on-one interviews** with AI personas that respond based on their attributes
- **Simulate focus groups** with multi-agent interactions driven by OCEAN personality traits
- **Calibrate against real data** to validate synthetic responses match human behavior

## Key Features

- 🧠 **Personality-Driven Responses**: OCEAN model determines interaction styles
- 🔍 **RAG-Based Attribute Retrieval**: Qdrant vector DB for semantic attribute search
- 🌐 **Contextual Awareness**: Integrates Google Trends and news for temporal relevance
- ✅ **Constraint Validation**: Hard/soft constraints ensure response consistency
- 📊 **Calibration Pipeline**: Compare synthetic vs. human data with confidence scores
- 🔬 **LangSmith Monitoring**: Full observability of agent workflows

## Architecture

```mermaid
graph TB
    A[User Request] --> B[FastAPI]
    B --> C{Route}
    C -->|Single| D[SinglePersonaGraph]
    C -->|Group| E[FocusGroupGraph]
    C -->|Calibration| F[CalibrationService]
    D --> G[Replicate LLM]
    E --> G
    D --> H[AttributeStore]
    E --> H
    H --> I[Qdrant Vector DB]
    D --> J[ContextualDataService]
    F --> K[MetricsService]
    K --> L[OpenAI Embeddings]
```

## Installation

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- API Keys: OpenAI, Replicate, Qdrant Cloud

### Setup

1. **Clone the repository**
```bash
git clone <repo-url>
cd smart_persona
```

2. **Create virtual environment**
```bash
python3 -m venv smart_persona_env
source smart_persona_env/bin/activate  # On Windows: smart_persona_env\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -e .
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

Required environment variables:
```
OPENAI_API_KEY=your_openai_key
REPLICATE_API_TOKEN=your_replicate_token
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_key
LANGCHAIN_API_KEY=your_langsmith_key  # Optional
LANGCHAIN_TRACING_V2=true  # Optional
```

## Quick Start

### Run the API

```bash
docker-compose up --build
```

Access Swagger UI at: `http://localhost:8000/docs`

### Run the Demo Notebook

```bash
jupyter notebook demos/smart_persona_demo.ipynb
```

## API Endpoints

- `POST /conversations/ask` - Single persona conversation
- `POST /focus-groups/run` - Simulate focus group
- `POST /calibration/run` - Run calibration study

See [docs/API.md](docs/API.md) for detailed documentation.

## Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src
```

## Project Structure

```
smart_persona/
├── src/
│   ├── core/          # Domain models (Persona, Attributes, etc.)
│   ├── data/          # Data layer (Qdrant, contextual, historical)
│   ├── agents/        # LangGraph workflows
│   ├── services/      # Business logic
│   ├── api/           # FastAPI routes
│   └── config/        # Settings
├── tests/             # Test suite
├── demos/             # Jupyter notebooks
└── docs/              # Documentation
```

## Documentation

- [API Documentation](docs/API.md)
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Demo Notebook](demos/smart_persona_demo.ipynb)

## Tech Stack

- **LLM**: Replicate (Llama 3 70B)
- **Embeddings**: OpenAI text-embedding-3-small
- **Vector DB**: Qdrant Cloud
- **Workflow**: LangGraph
- **API**: FastAPI
- **Observability**: LangSmith

## License

MIT
