import sys
import os
from unittest.mock import MagicMock

# Add smart_persona directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.persona import Persona, Demographics, Psychographics, OceanScores
from src.data.attribute_store import AttributeStore
from src.data.contextual_data import ContextualDataService
from src.data.synthetic_generator import SyntheticPopulationGenerator

def test_imports_and_instantiation():
    print("Testing imports and instantiation...")

    # Test Persona Model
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
        id="123", name="Test", demographics=demo,
        psychographics=psycho, ocean=ocean, identity_summary="Test Persona"
    )
    print(f"Persona created: {persona.name}")

    # Test AttributeStore (Mocked)
    mock_client = MagicMock()
    mock_embedder = MagicMock()
    store = AttributeStore(mock_client, mock_embedder)
    print("AttributeStore instantiated")

    # Test ContextualDataService
    service = ContextualDataService(news_api_key="fake_key")
    print("ContextualDataService instantiated")

    # Test Generator
    gen = SyntheticPopulationGenerator()
    pop = gen.generate_population(1, {})
    print(f"Generated {len(pop)} persona")

    print("All tests passed!")

if __name__ == "__main__":
    test_imports_and_instantiation()
