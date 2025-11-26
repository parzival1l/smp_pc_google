from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid

from ...agents.graphs.focus_group import FocusGroupGraph, FocusGroupResult
from ...services.persona_manager import PersonaManager
from ...services.insight_extractor import InsightExtractor
from ...api.routes.conversations import get_persona_manager

router = APIRouter(prefix="/focus-groups", tags=["focus-groups"])

class FocusGroupRequest(BaseModel):
    persona_ids: List[str]
    questions: List[str]
    session_name: Optional[str] = None

class FocusGroupResponse(BaseModel):
    session_id: str
    transcript: List[dict]
    summary: str
    participant_count: int
    question_count: int
    insights: List[str]

def get_focus_group_graph(
    persona_manager: PersonaManager = Depends(get_persona_manager)
):
    return FocusGroupGraph(persona_manager=persona_manager)

def get_insight_extractor():
    return InsightExtractor()

@router.post("/run", response_model=FocusGroupResponse)
async def run_focus_group(
    request: FocusGroupRequest,
    focus_group_graph: FocusGroupGraph = Depends(get_focus_group_graph),
    insight_extractor: InsightExtractor = Depends(get_insight_extractor)
):
    """
    Run a synthetic focus group session.
    """
    if len(request.persona_ids) < 2:
        raise HTTPException(400, "Focus group requires at least 2 personas")
    if len(request.persona_ids) > 8:
        raise HTTPException(400, "Focus group limited to 8 personas")

    session_id = str(uuid.uuid4())

    try:
        # Run focus group
        result = await focus_group_graph.run(
            session_id=session_id,
            persona_ids=request.persona_ids,
            questions=request.questions
        )

        # Extract insights (parallelize in real app)
        insights = await insight_extractor.extract(result.transcript)
        summary = await insight_extractor.summarize(result.transcript)

        return FocusGroupResponse(
            session_id=session_id,
            transcript=result.transcript,
            summary=summary,
            participant_count=len(request.persona_ids),
            question_count=len(request.questions),
            insights=insights
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
