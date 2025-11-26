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
from src.agents.graphs.focus_group import FocusGroupGraph

async def test_focus_group_graph():
    print("Testing Focus Group Graph...")

    # Mock dependencies
    mock_persona_manager = MagicMock(spec=PersonaManager)

    # Create dummy personas
    def create_persona(id, name, extraversion):
        demo = Demographics(
            age=30, gender="Male", location="Toronto", region="ON",
            income_bracket="Medium", education_level="Bachelor",
            employment_status="Employed", marital_status="Single"
        )
        ocean = OceanScores(
            openness=80, conscientiousness=70, extraversion=extraversion,
            agreeableness=50, neuroticism=40
        )
        psycho = Psychographics(
            values=["Freedom"], interests=["Coding"], lifestyle="Urban",
            media_consumption={}, shopping_behavior="Rational",
            brand_affinity=[], decision_style="Logic",
            risk_tolerance="High", tech_savviness="High"
        )
        return Persona(
            id=id, name=name, demographics=demo,
            psychographics=psycho, ocean=ocean, identity_summary=name
        )

    p1 = create_persona("p1", "Extrovert", 90)
    p2 = create_persona("p2", "Introvert", 20)

    # Mock get to return correct persona
    async def get_persona(pid):
        return p1 if pid == "p1" else p2

    mock_persona_manager.get = AsyncMock(side_effect=get_persona)

    # Instantiate Graph
    try:
        graph = FocusGroupGraph(persona_manager=mock_persona_manager)

        # Mock LLM
        graph.llm = MagicMock()
        graph.llm.invoke = MagicMock(return_value="Mocked group response")

        print("Graph instantiated successfully")

        # Run graph
        result = await graph.run(
            session_id="test_fg_session",
            persona_ids=["p1", "p2"],
            questions=["What do you think about remote work?"]
        )

        print(f"Focus Group Result: {len(result.transcript)} items in transcript")
        print(f"Participants: {result.participants}")
        print("Test passed!")

    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_focus_group_graph())
