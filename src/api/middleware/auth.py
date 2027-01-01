"""Single-reviewer research access; not patient-level or multi-tenant auth."""
import hmac
import os
from starlette.responses import JSONResponse

_PUBLIC = {"/api/v1", "/api/v1/"}

class ResearchPrivateGate:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        if scope.get("method") == "GET" and scope.get("path") in _PUBLIC:
            return await self.app(scope, receive, send)
        key = os.getenv("EPISPY_RESEARCH_KEY", "")
        if len(key) < 32:
            return await JSONResponse({"detail":"Private research access unavailable."}, status_code=503,
                                      headers={"Cache-Control":"no-store"})(scope, receive, send)
        headers=[value for name,value in scope.get("headers",()) if name.lower()==b"authorization"]
        expected=b"Bearer "+key.encode("utf-8")
        if len(headers)!=1 or not hmac.compare_digest(headers[0],expected):
            return await JSONResponse({"detail":"Private research access required."},status_code=401,
                                      headers={"Cache-Control":"no-store"})(scope,receive,send)
        # Never expose the reviewer key to application handlers or logging.
        inner=dict(scope)
        inner["headers"]=[(name,value) for name,value in scope.get("headers",()) if name.lower()!=b"authorization"]
        await self.app(inner,receive,send)
