from fastapi import APIRouter, HTTPException
router = APIRouter()

@router.post("/ingest")
def ingest():
    raise HTTPException(status_code=503,detail="Patient and live-feed ingestion disabled in research preview.")
