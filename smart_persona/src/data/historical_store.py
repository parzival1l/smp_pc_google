from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class CalibrationStudy(BaseModel):
    """Historical study data for calibration"""
    study_id: str
    study_type: str  # "focus_group", "survey", "interview"
    conducted_at: datetime
    questions: List[dict]  # {id, text, type, topic}
    participants: List[dict]  # {id, demographics, responses}

class HistoricalStudyDatabase:
    """
    Database for retrieving historical study data.
    In a real implementation, this would connect to a SQL database.
    For now, we'll use a mock in-memory store.
    """

    def __init__(self):
        self._studies: Dict[str, CalibrationStudy] = {}

    async def get_study(self, study_id: str) -> CalibrationStudy:
        """Get study by ID"""
        if study_id not in self._studies:
            raise ValueError(f"Study {study_id} not found")
        return self._studies[study_id]

    async def save_study(self, study: CalibrationStudy):
        """Save study data"""
        self._studies[study.study_id] = study
