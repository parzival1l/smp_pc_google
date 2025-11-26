from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class CalibrationQuestion(BaseModel):
    """A question in a calibration study"""
    id: str
    text: str
    type: str = "open"  # "open", "likert", "multiple_choice"
    topic: Optional[str] = None
    human_stats: Optional[Dict[str, float]] = None  # Distribution of human responses

class CalibrationStudy(BaseModel):
    """Historical study data for calibration"""
    id: str
    name: str
    description: str
    study_type: str = "survey"  # "focus_group", "survey", "interview"
    conducted_at: datetime = datetime.utcnow()
    questions: List[CalibrationQuestion]
    participants: Optional[List[dict]] = None  # {id, demographics, responses}

class HistoricalStudyDatabase:
    """
    Database for retrieving historical study data.
    In a real implementation, this would connect to a SQL database.
    For now, we'll use a mock in-memory store.
    """

    def __init__(self):
        self._studies: Dict[str, CalibrationStudy] = {}

    def get_study(self, study_id: str) -> CalibrationStudy:
        """Get study by ID"""
        if study_id not in self._studies:
            raise ValueError(f"Study {study_id} not found")
        return self._studies[study_id]

    def save_study(self, study: CalibrationStudy):
        """Save study data"""
        self._studies[study.id] = study
