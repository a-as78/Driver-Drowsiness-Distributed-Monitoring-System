import os
from pathlib import Path

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

MANAGER_URL = os.getenv("OBSERVER_MANAGER_BASE_URL", "http://localhost:8000").rstrip("/")
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Driver Drowsiness Observer UI", docs_url=None, redoc_url=None)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (STATIC_DIR / "index.html").read_text()


@app.get("/health")
async def health_proxy() -> Response:
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(f"{MANAGER_URL}/health", timeout=5)
            return Response(content=r.content, status_code=r.status_code, media_type="application/json")
        except Exception:
            return Response(
                content='{"status":"error","detail":"Manager unreachable"}',
                status_code=503,
                media_type="application/json",
            )


@app.api_route("/api/{path:path}", methods=["GET", "POST"])
async def proxy(path: str, request: Request) -> Response:
    url = f"{MANAGER_URL}/api/{path}"
    body = await request.body()
    async with httpx.AsyncClient() as client:
        try:
            if request.method == "GET":
                r = await client.get(url, params=dict(request.query_params), timeout=10)
            else:
                r = await client.post(
                    url,
                    content=body,
                    headers={"Content-Type": "application/json"},
                    timeout=10,
                )
        except httpx.ConnectError:
            return Response(
                content='{"detail":"Manager service unreachable"}',
                status_code=503,
                media_type="application/json",
            )
    return Response(content=r.content, status_code=r.status_code, media_type="application/json")
