from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams, Distance, PointStruct,
    Filter, FieldCondition, MatchValue
)
from typing import List, Optional, Any
import hashlib
from ..core.attributes import Attribute, RetrievedAttribute
from ..core.constraints import Constraint

class AttributeStore:
    """
    Vector database for persona attributes.
    Enables semantic retrieval of relevant attributes based on questions.
    """

    COLLECTION_NAME = "persona_attributes"
    EMBEDDING_DIM = 1536  # OpenAI ada-002

    def __init__(
        self,
        qdrant_client: QdrantClient,
        embedding_model: Any # Type hint as Any to avoid circular dependency or specific lib requirement for now
    ):
        self.client = qdrant_client
        self.embedder = embedding_model
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if not exists"""
        collections = self.client.get_collections().collections
        if self.COLLECTION_NAME not in [c.name for c in collections]:
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self.EMBEDDING_DIM,
                    distance=Distance.COSINE
                )
            )

    async def index_persona_attributes(
        self,
        persona_id: str,
        attributes: List[Attribute]
    ):
        """Index all attributes for a persona"""
        points = []
        for attr in attributes:
            # Create searchable text from attribute
            searchable_text = f"{attr.category}: {attr.name} = {attr.value}. {attr.description}"
            embedding = await self.embedder.embed(searchable_text)

            point_id = self._generate_point_id(persona_id, attr.id)
            points.append(PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "persona_id": persona_id,
                    "attribute_id": attr.id,
                    "category": attr.category,
                    "name": attr.name,
                    "value": attr.value,
                    "constraint_type": attr.constraint_type,  # "hard" or "soft"
                    "description": attr.description,
                    "relevance_domains": attr.relevance_domains  # e.g., ["purchase", "opinion"]
                }
            ))

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points
        )

    async def retrieve_relevant_attributes(
        self,
        persona_id: str,
        question: str,
        question_type: Optional[str] = None,
        limit: int = 20,
        score_threshold: float = 0.65
    ) -> List[RetrievedAttribute]:
        """
        Retrieve attributes relevant to the question.

        Args:
            persona_id: The persona to retrieve attributes for
            question: The question being asked
            question_type: Optional filter (e.g., "purchase_intent", "opinion")
            limit: Max attributes to return
            score_threshold: Minimum similarity score
        """
        question_embedding = await self.embedder.embed(question)

        # Build filter
        must_conditions = [
            FieldCondition(key="persona_id", match=MatchValue(value=persona_id))
        ]
        if question_type:
            must_conditions.append(
                FieldCondition(
                    key="relevance_domains",
                    match=MatchValue(value=question_type)
                )
            )

        results = self.client.search(
            collection_name=self.COLLECTION_NAME,
            query_vector=question_embedding,
            query_filter=Filter(must=must_conditions),
            limit=limit,
            score_threshold=score_threshold
        )

        return [
            RetrievedAttribute(
                attribute_id=r.payload["attribute_id"],
                category=r.payload["category"],
                name=r.payload["name"],
                value=r.payload["value"],
                constraint_type=r.payload["constraint_type"],
                relevance_score=r.score
            )
            for r in results
        ]

    async def get_hard_constraints(
        self,
        persona_id: str,
        question_type: str
    ) -> List[Constraint]:
        """Get hard constraints that must be respected"""
        results = self.client.scroll(
            collection_name=self.COLLECTION_NAME,
            scroll_filter=Filter(must=[
                FieldCondition(key="persona_id", match=MatchValue(value=persona_id)),
                FieldCondition(key="constraint_type", match=MatchValue(value="hard")),
                FieldCondition(key="relevance_domains", match=MatchValue(value=question_type))
            ]),
            limit=100
        )

        return [
            Constraint(
                attribute=r.payload["name"],
                type="hard",
                value=r.payload["value"],
                description=r.payload["description"]
            )
            for r in results[0]
        ]

    def _generate_point_id(self, persona_id: str, attribute_id: str) -> str:
        """Generate deterministic point ID"""
        combined = f"{persona_id}:{attribute_id}"
        return hashlib.md5(combined.encode()).hexdigest()
