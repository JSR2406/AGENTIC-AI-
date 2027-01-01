"""Offline synthetic counts only. No patient information, providers, or feeds."""
import asyncio
import json
from unittest.mock import patch
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.middleware.auth import ResearchPrivateGate
from src.api.middleware.rate_limiting import ResearchRateLimit, ResearchBodyLimit

KEY="synthetic-review-key-only-0123456789"
AUTH={"Authorization":"Bearer "+KEY}
PATH="/api/v1/prediction/analyze"
PAYLOAD={"source":"synthetic_fixture","start_date":"2025-01-01","end_date":"2025-01-02",
         "observations":[{"day":"2025-01-01","count":3},{"day":"2025-01-02","count":0}]}

@pytest.fixture(autouse=True)
def key(monkeypatch):
    monkeypatch.setenv("EPISPY_RESEARCH_KEY",KEY)

def test_private_routes_fail_closed_without_key_or_invalid_key(monkeypatch):
    c=TestClient(app)
    assert c.get("/api/v1/").status_code==200
    for route in ("/api/v1/detailed","/api/v1/metrics","/api/v1/alerts/status","/api/v1/prediction/risk-assessment"):
        assert c.get(route).status_code==401
        assert c.get(route,headers={"Authorization":"Bearer bad"}).status_code==401
    assert c.post(PATH,json=PAYLOAD).status_code==401
    monkeypatch.delenv("EPISPY_RESEARCH_KEY")
    assert c.post(PATH,json=PAYLOAD,headers=AUTH).status_code==503


def test_complete_synthetic_counts_only_and_no_risk_invention():
    c=TestClient(app)
    response=c.post(PATH,json=PAYLOAD,headers=AUTH)
    assert response.status_code==200
    body=response.json()
    assert body["status"]=="descriptive_only" and body["research_only"] is True
    assert body["source"]=="caller_declared_synthetic_fixture"
    assert body["observed_total"]==3 and body["missing_days"]==0
    assert all(body[field] is None for field in ("risk_score","outbreak_probability","predicted_peak_date","confidence_score"))
    assert body["recommended_actions"]==body["affected_locations"]==[]
    assert response.headers["Cache-Control"]=="no-store"


def test_missing_days_empty_data_and_real_zero_are_distinct():
    c=TestClient(app)
    for observations in ([],[{"day":"2025-01-01","count":0}]):
        body=c.post(PATH,json={**PAYLOAD,"observations":observations},headers=AUTH).json()
        assert body["status"]=="insufficient_data" and body["observed_total"] is None
    zeros=[{"day":"2025-01-01","count":0},{"day":"2025-01-02","count":0}]
    body=c.post(PATH,json={**PAYLOAD,"observations":zeros},headers=AUTH).json()
    assert body["observed_total"]==0 and body["status"]=="descriptive_only"


def test_invalid_scope_dates_and_no_patient_like_fields_echoed():
    c=TestClient(app)
    invalid=[
        {**PAYLOAD,"source":"live_feed"},
        {**PAYLOAD,"patient_data":[{"patient_id":"synthetic-marker-never-real"}]},
        {**PAYLOAD,"observations":[{"day":"2025-01-01","count":1,"location":"fixture-marker"}]},
        {**PAYLOAD,"observations":[{"day":"2025-01-03","count":1}]},
        {**PAYLOAD,"observations":[{"day":"2025-01-01","count":1},{"day":"2025-01-01","count":2}]},
        {**PAYLOAD,"observations":[{"day":"2025-01-01","count":-1}]},
        {**PAYLOAD,"observations":[{"day":"2025-01-01","count":"1"}]},
        {**PAYLOAD,"end_date":"2024-01-01"},
        {**PAYLOAD,"end_date":"2027-01-01"},
    ]
    for data in invalid:
        response=c.post(PATH,json=data,headers=AUTH)
        assert response.status_code==422
        assert "fixture-marker" not in response.text
        assert "synthetic-marker-never-real" not in response.text


def test_operational_endpoints_do_not_claim_alert_or_monitoring():
    c=TestClient(app)
    assert c.get("/api/v1/prediction/risk-assessment",headers=AUTH).status_code==503
    assert c.post("/api/v1/prediction/continuous-monitoring",headers=AUTH).status_code==503
    assert c.post("/api/v1/alerts/generate",headers=AUTH).status_code==503
    assert c.post("/api/v1/data/ingest",headers=AUTH).status_code==503
    assert c.get("/api/v1/alerts/status",headers=AUTH).json()["status"]=="disabled"
    assert c.get("/api/v1/detailed",headers=AUTH).json()["components"]["inference"]=="not_run"


def test_rate_and_body_limits_before_route_execution():
    isolated=FastAPI()
    hits=[]
    @isolated.post("/work")
    def work():
        hits.append(True)
        return {"ok":True}
    isolated.add_middleware(ResearchBodyLimit,max_bytes=20)
    isolated.add_middleware(ResearchRateLimit,limit=2,period=60)
    isolated.add_middleware(ResearchPrivateGate)
    c=TestClient(isolated)
    assert c.post("/work",content=b"x"*100,headers=AUTH).status_code==413
    assert c.post("/work",content=b"x",headers=AUTH).status_code==200
    assert c.post("/work",content=b"x",headers=AUTH).status_code==429
    assert len(hits)==1


def test_stream_body_budget_and_timeout_are_enforced_without_content_length():
    messages=[]
    async def fixture_app(scope,receive,send):
        raise AssertionError("Oversized request reached handler")
    middleware=ResearchBodyLimit(fixture_app,max_bytes=4,timeout=.01)
    scope={"type":"http","method":"POST","headers":[]}
    chunks=iter([{"type":"http.request","body":b"abc","more_body":True},{"type":"http.request","body":b"de","more_body":False}])
    async def receive():
        return next(chunks)
    async def send(message):
        messages.append(message)
    asyncio.run(middleware(scope,receive,send))
    assert messages[0]["status"]==413
    messages.clear()
    async def stall():
        await asyncio.sleep(10)
    asyncio.run(middleware(scope,stall,send))
    assert messages[0]["status"]==408
