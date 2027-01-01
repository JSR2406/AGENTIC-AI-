"""Bound private research requests before parsing any body."""
import asyncio
from collections import deque
import time
from starlette.responses import JSONResponse

class ResearchRateLimit:
    """Fixed per-process reviewer allowance; no unbounded IP/session dictionary."""
    def __init__(self, app, limit=30, period=60):
        self.app=app
        self.limit=limit
        self.period=period
        self.events=deque()

    async def __call__(self, scope, receive, send):
        if scope["type"]!="http" or (scope.get("method")=="GET" and scope.get("path") in {"/api/v1","/api/v1/"}):
            return await self.app(scope,receive,send)
        now=time.monotonic()
        while self.events and now-self.events[0]>=self.period:
            self.events.popleft()
        if len(self.events)>=self.limit:
            return await JSONResponse({"detail":"Research request limit reached."},status_code=429,
                                      headers={"Retry-After":"60","Cache-Control":"no-store"})(scope,receive,send)
        self.events.append(now)
        await self.app(scope,receive,send)


class ResearchBodyLimit:
    def __init__(self, app, max_bytes=64*1024, timeout=5):
        self.app=app
        self.max_bytes=max_bytes
        self.timeout=timeout

    async def __call__(self, scope, receive, send):
        if scope["type"]!="http" or scope.get("method") not in ("POST","PUT","PATCH","DELETE"):
            return await self.app(scope,receive,send)
        headers=scope.get("headers", ())
        lengths=[value for name,value in headers if name.lower()==b"content-length"]
        encodings=[value for name,value in headers if name.lower()==b"content-encoding"]
        if len(lengths)>1 or any(not value.isdigit() or len(value)>12 for value in lengths):
            return await JSONResponse({"detail":"Invalid request length."},status_code=400)(scope,receive,send)
        if lengths and int(lengths[0])>self.max_bytes:
            return await JSONResponse({"detail":"Research request too large."},status_code=413)(scope,receive,send)
        if encodings and encodings != [b"identity"]:
            return await JSONResponse({"detail":"Compressed request bodies unsupported."},status_code=415)(scope,receive,send)
        async def collect():
            chunks=[]
            total=0
            while True:
                message=await receive()
                if message["type"]=="http.disconnect":
                    raise ConnectionError()
                chunk=message.get("body",b"")
                total+=len(chunk)
                if total>self.max_bytes:
                    raise OverflowError()
                if chunk:
                    chunks.append(chunk)
                if not message.get("more_body",False):
                    return b"".join(chunks)
        try:
            body=await asyncio.wait_for(collect(),timeout=self.timeout)
        except asyncio.TimeoutError:
            return await JSONResponse({"detail":"Research request timed out."},status_code=408)(scope,receive,send)
        except OverflowError:
            return await JSONResponse({"detail":"Research request too large."},status_code=413)(scope,receive,send)
        except ConnectionError:
            return
        replayed=False
        async def replay():
            nonlocal replayed
            if not replayed:
                replayed=True
                return {"type":"http.request","body":body,"more_body":False}
            return await receive()
        await self.app(scope,replay,send)
