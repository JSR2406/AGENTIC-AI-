"""Descriptive synthetic summaries; no epidemic-risk inference."""
from datetime import datetime, timezone
import secrets
from fastapi import APIRouter, HTTPException
from ..schemas.prediction import SyntheticAnalysisRequest, SyntheticAnalysisResponse

router=APIRouter()

@router.post("/analyze",response_model=SyntheticAnalysisResponse)
def analyze_epidemic_data(request: SyntheticAnalysisRequest) -> SyntheticAnalysisResponse:
    expected=(request.end_date-request.start_date).days+1
    observed=len(request.observations)
    missing=expected-observed
    # Sum only complete caller-declared synthetic counts. Missing days are not zero.
    return SyntheticAnalysisResponse(
        analysis_id=secrets.token_hex(16),
        status="descriptive_only" if observed and not missing else "insufficient_data",
        observation_days=observed,expected_days=expected,missing_days=missing,
        observed_total=sum(row.count for row in request.observations) if observed and not missing else None,
        analysis_timestamp=datetime.now(timezone.utc),
        notice="Synthetic fixture only; no validated epidemic forecast, medical advice, or operational action.",
    )

@router.get("/risk-assessment")
def get_current_risk_assessment():
    raise HTTPException(status_code=503,detail="No validated live data or risk model. Risk assessment unavailable.")

@router.post("/continuous-monitoring")
def start_continuous_monitoring():
    raise HTTPException(status_code=503,detail="Continuous monitoring is disabled in research preview.")
