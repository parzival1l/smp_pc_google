from typing import List, Optional
from ..data.attribute_store import AttributeStore
from ..core.attributes import RetrievedAttribute
from ..core.constraints import Constraint

class AttributeRetrievalService:
    """
    Business logic for attribute retrieval.
    Wraps AttributeStore to provide higher-level retrieval operations.
    """

    def __init__(self, attribute_store: AttributeStore):
        self.store = attribute_store

    async def get_relevant_context(
        self,
        persona_id: str,
        question: str,
        question_type: Optional[str] = None
    ) -> dict:
        """
        Get all relevant context for a question:
        - Relevant attributes (soft constraints)
        - Hard constraints
        """

        # Get hard constraints first
        hard_constraints = []
        if question_type:
            hard_constraints = await self.store.get_hard_constraints(
                persona_id=persona_id,
                question_type=question_type
            )

        # Get relevant attributes
        attributes = await self.store.retrieve_relevant_attributes(
            persona_id=persona_id,
            question=question,
            question_type=question_type
        )

        # Filter attributes: separate soft constraints from general info
        soft_constraints = []
        general_info = []

        hard_ids = {c.attribute for c in hard_constraints} # Simplified matching

        for attr in attributes:
            if attr.constraint_type == "hard":
                # If we missed it in hard constraints query (e.g. different domain), add it
                # But usually hard constraints are domain specific
                pass
            elif attr.constraint_type == "soft":
                soft_constraints.append(attr)
            else:
                general_info.append(attr)

        return {
            "hard_constraints": hard_constraints,
            "soft_constraints": soft_constraints,
            "general_attributes": general_info
        }
