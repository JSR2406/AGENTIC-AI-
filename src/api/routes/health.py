"""Process health only, not evidence of clinical readiness or model quality."""
from fastapi import APIRouter

router=APIRouter()

@router.get("/")
def health_check():
    return {"status":"healthy","service":"synthetic-research-api","research_only":True,
            "models":"not_run","live_data":"disabled"}

@router.get("/detailed")
def detailed_health_check():
    return {"status":"research_only","components":{"inference":"not_run","live_data":"disabled",
            "monitoring":"disabled","alerts":"disabled"}}

@router.get("/metrics")
def get_metrics():
    return {"status":"unavailable","notice":"Host metrics not exposed by research preview."}
