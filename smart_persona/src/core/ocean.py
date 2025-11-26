from pydantic import BaseModel, Field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .persona import InteractionStyle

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
        # Avoid circular import at runtime
        from .persona import InteractionStyle

        return InteractionStyle(
            speaking_eagerness=self.extraversion / 100,
            agreeableness_tendency="agreeable" if self.agreeableness > 70
                                   else "contrarian" if self.agreeableness < 40
                                   else "neutral",
            novelty_seeking=self.openness / 100,
            emotional_stability=1 - (self.neuroticism / 100)
        )
