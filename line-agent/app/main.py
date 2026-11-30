"""Point d'entrée FastAPI : assemble routes, interface admin statique, planificateur."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import config, db, logging_setup
from .routes import admin_api, super_api, webhook
from .services import queue, scheduler

logging_setup.setup(config.settings.log_dir)
log = logging.getLogger("line_agent")
STATIC = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    recovered = queue.recover()
    if recovered:
        log.info("recovered %d interrupted events", recovered)
    queue.start()
    scheduler.start()
    log.info("LINE Agent started", extra={"worker": queue.running()})
    yield
    scheduler.stop()
    queue.stop()


app = FastAPI(title="LINE Agent", version="2.0.0", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """En-têtes de sécurité (anti-clickjacking, MIME sniffing, CSP stricte pour l'admin)."""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith("/admin"):
        response.headers.setdefault("Content-Security-Policy",
                                    "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                    "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        response.headers.setdefault("Cache-Control", "no-cache")
    return response

app.include_router(webhook.router)
app.include_router(admin_api.router)
app.include_router(super_api.router)
app.mount("/admin", StaticFiles(directory=STATIC, html=True), name="admin")


@app.get("/")
def root():
    return RedirectResponse("/admin/")


@app.get("/health")
def health():
    """Sonde pour l'hébergeur : base accessible + état de la file d'attente."""
    try:
        db.row("SELECT 1 AS ok")
        return {"status": "ok", "worker": queue.running(), "queue": queue.stats()}
    except Exception:
        log.exception("health check failed")
        return JSONResponse({"status": "error"}, status_code=503)
