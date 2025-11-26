from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional

from ...services.calibration import CalibrationService, CalibrationReport
from ...services.reporting import ReportingService
from ...services.metrics import MetricsService
from ...services.persona_manager import PersonaManager
from ...data.historical_store import HistoricalStudyDatabase
from ...api.routes.conversations import get_single_persona_graph, get_persona_manager

router = APIRouter(prefix="/calibration", tags=["calibration"])

class CalibrationRequest(BaseModel):
    study_id: str
    persona_ids: List[str]

class CalibrationResponse(BaseModel):
    report: CalibrationReport
    markdown_summary: str

def get_metrics_service():
    return MetricsService()

def get_historical_db():
    return HistoricalStudyDatabase()

def get_calibration_service(
    historical_db: HistoricalStudyDatabase = Depends(get_historical_db),
    persona_graph = Depends(get_single_persona_graph),
    metrics_service: MetricsService = Depends(get_metrics_service),
    persona_manager: PersonaManager = Depends(get_persona_manager)
):
    return CalibrationService(
        historical_db=historical_db,
        persona_graph=persona_graph,
        metrics_service=metrics_service,
        persona_manager=persona_manager
    )

def get_reporting_service():
    return ReportingService()

@router.post("/run", response_model=CalibrationResponse)
async def run_calibration(
    request: CalibrationRequest,
    calibration_service: CalibrationService = Depends(get_calibration_service),
    reporting_service: ReportingService = Depends(get_reporting_service)
):
    """
    Run a calibration study.
    """
    try:
        report = await calibration_service.run_calibration(
            study_id=request.study_id,
            persona_ids=request.persona_ids
        )

        summary = reporting_service.generate_markdown_report(report)

        return CalibrationResponse(
            report=report,
            markdown_summary=summary
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
