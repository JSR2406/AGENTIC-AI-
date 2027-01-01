"""Private synthetic-data research API; no model or database calls at startup."""
import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .routes import health, prediction, alerts, data_ingestion
from .middleware.auth import ResearchPrivateGate
from .middleware.rate_limiting import ResearchBodyLimit, ResearchRateLimit

app = FastAPI(
    title="EpiSPY Synthetic Research Preview",
    description="Synthetic aggregated observations only. No medical, public-health or operational advice.",
    version="0.2.0",
    debug=False,
)

@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Never echo supplied records, untrusted text, location, credentials or input fragments.
    return JSONResponse({"detail":"Invalid synthetic research request."},status_code=422,
                        headers={"Cache-Control":"no-store"})

@app.exception_handler(Exception)
async def internal_error(request: Request, exc: Exception):
    logging.getLogger(__name__).error("Research request failed")
    return JSONResponse({"detail":"Research request failed."},status_code=500,
                        headers={"Cache-Control":"no-store"})

@app.middleware("http")
async def no_store(request: Request, call_next):
    response=await call_next(request)
    response.headers["Cache-Control"]="no-store"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response

# Outermost authentication, then quota, then bounded body parsing.
app.add_middleware(ResearchBodyLimit)
app.add_middleware(ResearchRateLimit)
app.add_middleware(ResearchPrivateGate)
app.include_router(health.router,prefix="/api/v1",tags=["Health"])
app.include_router(prediction.router,prefix="/api/v1/prediction",tags=["Synthetic research"])
app.include_router(alerts.router,prefix="/api/v1/alerts",tags=["Disabled operational controls"])
app.include_router(data_ingestion.router,prefix="/api/v1/data",tags=["Data ingestion"])
