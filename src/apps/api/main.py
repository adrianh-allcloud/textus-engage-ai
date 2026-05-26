"""FastAPI application entrypoint. Mangum adapts it to API Gateway."""

import os

from fastapi import FastAPI
from mangum import Mangum

from .routes import webhooks, tools

app = FastAPI(
    title="textus-lead-qualification API",
    version="1.0.0",
    root_path=os.environ.get("API_ROOT_PATH", ""),
)

app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
app.include_router(tools.router, prefix="/tools", tags=["tools"])


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


# Lambda handler for API Gateway integration via Mangum.
handler = Mangum(app, lifespan="off")
