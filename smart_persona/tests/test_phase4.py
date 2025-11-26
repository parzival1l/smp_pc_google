import sys
import os
import asyncio
from unittest.mock import MagicMock, AsyncMock
from datetime import datetime
from dotenv import load_dotenv

# Load env vars
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.services.calibration import CalibrationService, CalibrationReport
from src.services.metrics import MetricsService
from src.services.reporting import ReportingService
from src.data.historical_store import HistoricalStudyDatabase, CalibrationStudy, CalibrationQuestion
from src.agents.graphs.single_persona import SinglePersonaGraph

async def test_calibration_pipeline():
    print("Testing Calibration Pipeline...")

    # Mock dependencies
    mock_db = MagicMock(spec=HistoricalStudyDatabase)
    mock_graph = MagicMock(spec=SinglePersonaGraph)
    mock_metrics = MagicMock(spec=MetricsService)
    mock_persona_manager = MagicMock()

    # Setup Mock Data
    study = CalibrationStudy(
        id="test_study",
        name="Test Study",
        description="Test",
        questions=[
            CalibrationQuestion(
                id="q1",
                text="Do you like coffee?",
                human_stats={"Yes": 0.8, "No": 0.2}
            )
        ]
    )
    mock_db.get_study.return_value = study

    # Mock Graph Response
    mock_res = MagicMock()
    mock_res.response = "Yes, I love coffee."
    mock_graph.run = AsyncMock(return_value=mock_res)

    # Mock Metrics
    mock_metrics.calculate_semantic_similarity = AsyncMock(return_value=0.85)

    # Instantiate Service
    service = CalibrationService(
        historical_db=mock_db,
        persona_graph=mock_graph,
        metrics_service=mock_metrics,
        persona_manager=mock_persona_manager
    )

    # Run Calibration
    print("Running calibration...")
    report = await service.run_calibration(
        study_id="test_study",
        persona_ids=["p1", "p2"]
    )

    print(f"Report generated: {report.run_id}")
    print(f"Overall Score: {report.overall_score}")

    # Test Reporting
    reporting = ReportingService()
    md = reporting.generate_markdown_report(report)
    print("Markdown report generated")

    if report.overall_score == 0.85 and "Calibration Report" in md:
        print("Test passed!")
    else:
        print("Test failed: Score mismatch or report generation failed")

if __name__ == "__main__":
    asyncio.run(test_calibration_pipeline())
