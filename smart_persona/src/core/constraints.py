from pydantic import BaseModel
from typing import Any

class Constraint(BaseModel):
    """Constraint definition for validation"""
    attribute: str
    type: str  # "hard" or "soft"
    value: Any
    description: str
