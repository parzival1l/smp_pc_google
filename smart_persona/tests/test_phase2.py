import sys
import os
import asyncio
from unittest.mock import MagicMock, AsyncMock
from dotenv import load_dotenv

# Load env vars
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.persona import Persona, Demographics, Psychographics, OceanScores
from src.services.persona_manager import PersonaManager
from src.services.attribute_retrieval import AttributeRetrievalService
from src.data.contextual_data import ContextualDataService
from src.agents.graphs.single_persona import SinglePersonaGraph

async def test_single_persona_graph():
    print("Testing Single Persona Graph...")

    # Mock dependencies
    mock_persona_manager = MagicMock(spec=PersonaManager)
    mock_attribute_service = MagicMock(spec=AttributeRetrievalService)
    mock_contextual_service = MagicMock(spec=ContextualDataService)

    # Create dummy persona
    demo = Demographics(
        age=30, gender="Male", location="Toronto", region="ON",
        income_bracket="Medium", education_level="Bachelor",
        employment_status="Employed", marital_status="Single"
    )
    ocean = OceanScores(
        openness=80, conscientiousness=70, extraversion=60,
        agreeableness=50, neuroticism=40
    )
    psycho = Psychographics(
        values=["Freedom"], interests=["Coding"], lifestyle="Urban",
        media_consumption={}, shopping_behavior="Rational",
        brand_affinity=[], decision_style="Logic",
        risk_tolerance="High", tech_savviness="High"
    )
    persona = Persona(
        id="test_id", name="Test Persona", demographics=demo,
        psychographics=psycho, ocean=ocean, identity_summary="Test Persona"
    )

    # Setup mocks
    mock_persona_manager.get = AsyncMock(return_value=persona)
    mock_attribute_service.get_relevant_context = AsyncMock(return_value={})
    mock_contextual_service.get_contextual_enrichment = AsyncMock(return_value=None)
    mock_contextual_service.format_for_prompt = MagicMock(return_value="")

    # Instantiate Graph
    # Note: This will try to init Replicate client, which might fail if no API token
    # We'll mock the LLM inside the graph if possible, or expect failure if token missing
    try:
        graph = SinglePersonaGraph(
            persona_manager=mock_persona_manager,
            attribute_service=mock_attribute_service,
            contextual_service=mock_contextual_service
        )

        # Mock LLM calls to avoid real API usage during basic test
        graph.llm = MagicMock()
        graph.llm.invoke = MagicMock(return_value="Mocked response")
        graph.validation_llm = MagicMock()
        graph.validation_llm.invoke = MagicMock(return_value='{"hard_constraints_satisfied": true, "soft_alignment_score": 90}')

        print("Graph instantiated successfully")

        # Run graph
        result = await graph.run(
            session_id="test_session",
            persona_id="test_id",
            question="What do you think about AI?"
        )

        print(f"Graph execution result: {result.response}")
        print("Test passed!")

    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_single_persona_graph())
