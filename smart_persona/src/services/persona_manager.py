from typing import Dict, Optional, List
from ..core.persona import Persona
import uuid

class PersonaManager:
    """
    Manages persona lifecycle and storage.
    Currently uses in-memory storage, but designed to be swappable for DB.
    """

    def __init__(self):
        self._personas: Dict[str, Persona] = {}

    async def create(self, persona: Persona) -> Persona:
        """Create a new persona"""
        self._personas[persona.id] = persona
        return persona

    async def get(self, persona_id: str) -> Persona:
        """Get persona by ID"""
        if persona_id not in self._personas:
            raise ValueError(f"Persona {persona_id} not found")
        return self._personas[persona_id]

    async def list_all(self) -> List[Persona]:
        """List all personas"""
        return list(self._personas.values())

    async def delete(self, persona_id: str):
        """Delete a persona"""
        if persona_id in self._personas:
            del self._personas[persona_id]
