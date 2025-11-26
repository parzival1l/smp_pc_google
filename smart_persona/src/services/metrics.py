from typing import List, Dict, Any
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from langchain_community.embeddings import OpenAIEmbeddings
from ..config.settings import settings
import asyncio

class MetricsService:
    """
    Service for calculating comparison metrics between synthetic and human data.
    """

    def __init__(self):
        self.embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)

    async def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        if not text1 or not text2:
            return 0.0

        # In a real app, batch these
        emb1 = await asyncio.to_thread(self.embeddings.embed_query, text1)
        emb2 = await asyncio.to_thread(self.embeddings.embed_query, text2)

        return float(cosine_similarity([emb1], [emb2])[0][0])

    def calculate_distribution_match(self, dist1: Dict[str, float], dist2: Dict[str, float]) -> float:
        """
        Compare two probability distributions (e.g., Likert scales).
        Returns 1.0 - Jensen-Shannon distance (approx).
        Simple implementation: 1 - sum(abs(p - q))/2 (Total Variation Distance)
        """
        # Normalize keys
        all_keys = set(dist1.keys()) | set(dist2.keys())

        diff_sum = 0.0
        for key in all_keys:
            p = dist1.get(key, 0.0)
            q = dist2.get(key, 0.0)
            diff_sum += abs(p - q)

        return 1.0 - (diff_sum / 2.0)

    async def calculate_consistency_score(self, responses: List[str]) -> float:
        """
        Check internal consistency of a set of responses to similar questions.
        Returns average pairwise similarity.
        """
        if len(responses) < 2:
            return 1.0

        embeddings = await asyncio.to_thread(self.embeddings.embed_documents, responses)
        matrix = cosine_similarity(embeddings)

        # Average of upper triangle (excluding diagonal)
        n = len(responses)
        sum_sim = np.sum(matrix) - n # Subtract diagonal ones
        count = n * (n - 1)

        return float(sum_sim / count)
