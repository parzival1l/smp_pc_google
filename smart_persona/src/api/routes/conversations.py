from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Any
import uuid

from ...agents.graphs.single_persona import SinglePersonaGraph, ConversationResult
from ...services.persona_manager import PersonaManager
from ...services.attribute_retrieval import AttributeRetrievalService
from ...data.contextual_data import ContextualDataService
from ...data.attribute_store import AttributeStore
from ...config.settings import settings
from qdrant_client import QdrantClient
from langchain_community.embeddings import OpenAIEmbeddings

router = APIRouter(prefix="/conversations", tags=["conversations"])

class ConversationRequest(BaseModel):
    persona_id: str
    question: str
    session_id: Optional[str] = None

class ConversationResponse(BaseModel):
    session_id: str
    response: str
    confidence: Optional[float]
    question_type: Optional[str]
    metadata: dict

# Dependency Injection Setup
# In a real app, this would be cleaner with a DI framework or lifespan context
def get_qdrant_client():
    return QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY
    )

def get_embedding_model():
    return OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)

def get_attribute_store():
    return AttributeStore(
        qdrant_client=get_qdrant_client(),
        embedding_model=get_embedding_model()
    )

def get_persona_manager():
    return PersonaManager()

def get_attribute_service():
    return AttributeRetrievalService(attribute_store=get_attribute_store())

def get_contextual_service():
    # Placeholder API key for now if not set
    return ContextualDataService(news_api_key="placeholder")

def get_single_persona_graph():
    return SinglePersonaGraph(
        persona_manager=get_persona_manager(),
        attribute_service=get_attribute_service(),
        contextual_service=get_contextual_service()
    )

@router.post("/ask", response_model=ConversationResponse)
async def ask_persona(
    request: ConversationRequest,
    graph: SinglePersonaGraph = Depends(get_single_persona_graph)
):
    """
    Ask a question to a persona.
    """
    session_id = request.session_id or str(uuid.uuid4())

    # Ensure persona exists (mock for now if using empty manager)
    # In real flow, we'd seed or check DB

    try:
        result = await graph.run(
            session_id=session_id,
            persona_id=request.persona_id,
            question=request.question
        )

        return ConversationResponse(
            session_id=session_id,
            response=result.response,
            confidence=result.confidence_score,
            question_type=result.question_type,
            metadata={
                "constraints_applied": result.constraints_applied,
                "retries": result.retries
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
