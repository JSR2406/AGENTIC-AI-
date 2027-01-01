from fastapi import APIRouter, HTTPException

router=APIRouter()

@router.get("/status")
def get_alert_status():
    return {"status":"disabled","research_only":True,"notice":"No operational alert engine has been verified."}

@router.post("/generate")
def trigger_alert_generation():
    raise HTTPException(status_code=503,detail="Operational alert generation disabled.")
