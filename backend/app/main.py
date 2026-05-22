from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.audit import router as audit_router
from backend.app.api.doctor_decisions import router as doctor_decisions_router
from backend.app.api.examinations import router as examinations_router
from backend.app.api.health import router as health_router
from backend.app.api.ml import router as ml_router
from backend.app.api.predictions import router as predictions_router
from backend.app.api.uploads import router as uploads_router
from backend.app.core.config import get_settings
from backend.app.db.init_db import init_db


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router, prefix=settings.api_prefix)
    app.include_router(uploads_router, prefix=settings.api_prefix)
    app.include_router(ml_router, prefix=settings.api_prefix)
    app.include_router(predictions_router, prefix=settings.api_prefix)
    app.include_router(doctor_decisions_router, prefix=settings.api_prefix)
    app.include_router(examinations_router, prefix=settings.api_prefix)
    app.include_router(audit_router, prefix=settings.api_prefix)

    @app.on_event("startup")
    def on_startup() -> None:
        init_db()

    return app


app = create_app()
