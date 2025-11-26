from typing import List
from ..core.persona import Persona, Demographics, Psychographics, OceanScores
import random
import uuid

class SyntheticPopulationGenerator:
    """
    Generates synthetic personas based on target demographics.
    """

    def generate_population(self, count: int, target_demographics: dict) -> List[Persona]:
        """
        Generate a population of personas.

        Args:
            count: Number of personas to generate
            target_demographics: Distribution targets (e.g. {"age_18_34": 0.4})
        """
        population = []
        for _ in range(count):
            population.append(self._generate_persona(target_demographics))
        return population

    def _generate_persona(self, targets: dict) -> Persona:
        """Generate a single random persona based on targets"""
        # Simplified generation logic for now

        age = random.randint(18, 65)

        demographics = Demographics(
            age=age,
            gender=random.choice(["Male", "Female", "Non-binary"]),
            location=random.choice(["Toronto", "Vancouver", "Montreal"]),
            region=random.choice(["Ontario", "BC", "Quebec"]),
            income_bracket=random.choice(["Low", "Medium", "High"]),
            education_level=random.choice(["High School", "Bachelor", "Master"]),
            employment_status=random.choice(["Employed", "Unemployed", "Student"]),
            marital_status=random.choice(["Single", "Married", "Divorced"]),
            household_size=random.randint(1, 5)
        )

        psychographics = Psychographics(
            values=["Family", "Success"],
            interests=["Tech", "Sports"],
            lifestyle="Urban",
            media_consumption={"news": "online"},
            shopping_behavior="Impulsive",
            brand_affinity=["Nike", "Apple"],
            decision_style="Emotional",
            risk_tolerance="Medium",
            tech_savviness="High"
        )

        ocean = OceanScores(
            openness=random.randint(0, 100),
            conscientiousness=random.randint(0, 100),
            extraversion=random.randint(0, 100),
            agreeableness=random.randint(0, 100),
            neuroticism=random.randint(0, 100)
        )

        return Persona(
            id=str(uuid.uuid4()),
            name=f"Persona_{uuid.uuid4().hex[:8]}",
            demographics=demographics,
            psychographics=psychographics,
            ocean=ocean,
            identity_summary=f"{age} year old from {demographics.location}"
        )
