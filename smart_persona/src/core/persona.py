from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from enum import Enum
from datetime import datetime
from .ocean import OceanScores

class InteractionStyle(BaseModel):
    """Derived interaction tendencies"""
    speaking_eagerness: float = Field(ge=0.0, le=1.0)
    agreeableness_tendency: str  # "agreeable", "contrarian", "neutral"
    novelty_seeking: float = Field(ge=0.0, le=1.0)
    emotional_stability: float = Field(ge=0.0, le=1.0)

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
