from typing import List, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import asyncio

from ..data.historical_store import HistoricalStudyDatabase
from ..agents.graphs.single_persona import SinglePersonaGraph
from ..services.metrics import MetricsService
from ..services.persona_manager import PersonaManager

class CalibrationReport(BaseModel):
    study_id: str
    run_id: str
    timestamp: datetime
    overall_score: float
    semantic_similarity: float
    distribution_match: float
    sample_size: int
    details: Dict[str, Any]

class CalibrationService:
    """
    Runs calibration studies to validate synthetic personas.
    """

    def __init__(
        self,
        historical_db: HistoricalStudyDatabase,
        persona_graph: SinglePersonaGraph,
        metrics_service: MetricsService,
        persona_manager: PersonaManager
    ):
        self.db = historical_db
        self.graph = persona_graph
        self.metrics = metrics_service
        self.persona_manager = persona_manager

    async def run_calibration(self, study_id: str, persona_ids: List[str]) -> CalibrationReport:
        """
        Run a calibration study comparing synthetic personas to historical data.
        """
        study = self.db.get_study(study_id)
        if not study:
            raise ValueError(f"Study {study_id} not found")

        results = []

        # Run simulation for each question
        for q_idx, question in enumerate(study.questions):
            synthetic_responses = []

            # Get responses from all personas
            for pid in persona_ids:
                # Create a session per question/persona to keep it isolated
                res = await self.graph.run(
                    session_id=f"calib_{study_id}_{q_idx}_{pid}",
                    persona_id=pid,
                    question=question.text
                )
                synthetic_responses.append(res.response)

            # Calculate metrics for this question

            # 1. Semantic Similarity to "Typical" human response (if available)
            # For this MVP, we'll assume the study has a 'typical_response' field in metadata
            # or we just skip if not present.
            # Let's assume we compare against a "summary" of human responses if available.
            avg_sim = 0.0
            if question.human_stats:
                 # Mock logic: if human stats has 'top_answer', compare to that
                 top_answer = max(question.human_stats, key=question.human_stats.get)
                 sims = []
                 for r in synthetic_responses:
                     s = await self.metrics.calculate_semantic_similarity(r, top_answer)
                     sims.append(s)
                 avg_sim = sum(sims) / len(sims) if sims else 0.0

            # 2. Distribution Match (if applicable)
            # Hard to do with open text unless we classify first.
            # For MVP, we'll rely on semantic similarity as the main metric.

            results.append({
                "question": question.text,
                "semantic_similarity": avg_sim,
                "synthetic_responses": synthetic_responses
            })

        # Aggregate
        overall_sim = sum(r["semantic_similarity"] for r in results) / len(results) if results else 0.0

        return CalibrationReport(
            study_id=study_id,
            run_id=f"run_{int(datetime.utcnow().timestamp())}",
            timestamp=datetime.utcnow(),
            overall_score=overall_sim, # Weighted average in real app
            semantic_similarity=overall_sim,
            distribution_match=0.0, # Placeholder
            sample_size=len(persona_ids),
            details={"question_results": results}
        )
