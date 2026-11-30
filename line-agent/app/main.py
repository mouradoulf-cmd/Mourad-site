"""Point d'entrée FastAPI : assemble routes, interface admin statique, planificateur."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import db
from .routes import admin_api, super_api, webhook
from .services import scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
STATIC = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    scheduler.start()
    yield
    scheduler.stop()


app = FastAPI(title="LINE Agent", version="1.0.0", lifespan=lifespan)
app.include_router(webhook.router)
app.include_router(admin_api.router)
app.include_router(super_api.router)
app.mount("/admin", StaticFiles(directory=STATIC, html=True), name="admin")


@app.get("/")
def root():
    return RedirectResponse("/admin/")


@app.get("/health")
def health():
    return {"status": "ok"}
