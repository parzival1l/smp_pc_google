from pydantic import BaseModel
from typing import List, Optional, Any

class Attribute(BaseModel):
    """Base attribute definition"""
    id: str
    category: str
    name: str
    value: Any
    constraint_type: str  # "hard" or "soft"
    description: str
    relevance_domains: List[str]  # e.g., ["purchase", "opinion"]

class RetrievedAttribute(BaseModel):
    """Attribute retrieved from vector store"""
    attribute_id: str
    category: str
    name: str
    value: Any
    constraint_type: str
    relevance_score: float
