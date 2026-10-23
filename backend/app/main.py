"""Phase 8 — FastAPI main application."""
import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.app.core import data_loader
from backend.app.api import (
    health, location, cell_summary, recommendation,
    explainability, what_if, selection, websocket_selection, cropbot
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    data_loader.load_all()
    yield


app = FastAPI(
    title="Crop Suitability Decision Backend",
    description="ML-Based Crop Suitability Prediction — Coimbatore District, Tamil Nadu",
    version="0.8.0",
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    tb = traceback.format_exception(type(exc), exc, exc.__traceback__)
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "traceback": "".join(tb[-5:])},
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(location.router)
app.include_router(cell_summary.router)
app.include_router(recommendation.router)
app.include_router(explainability.router)
app.include_router(what_if.router)
app.include_router(selection.router)
app.include_router(websocket_selection.router)
app.include_router(cropbot.router)
