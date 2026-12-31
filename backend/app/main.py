from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.core.config import settings
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.api.sessions import router as session_router
from app.core.database import app_engine, analytics_engine
from app.api.schema import router as schema_router
from app.api.llm import router as llm_router
from app.api.queries import router as query_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered Natural Language to SQL "
        "and Intelligent Data Analytics Platform"
    ),
    debug=settings.DEBUG
)
app.include_router(auth_router)
app.include_router(session_router)
app.include_router(schema_router)
app.include_router(llm_router)
app.include_router(query_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to QueryMind AI",
        "version": settings.APP_VERSION
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV
    }
@app.get("/api/v1/ready")
def readiness_check():

    try:
        with app_engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        with analytics_engine.connect() as connection:
            connection.execute(text("SELECT 1"))

            read_only = connection.execute(
                text("SHOW transaction_read_only")
            ).scalar_one()

            if read_only != "on":
                raise HTTPException(
                    status_code=503,
                    detail="Analytics database configuration invalid"
                )

        return {
            "status": "ready",
            "application_database": "connected",
            "analytics_database": "connected",
            "analytics_read_only": True
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database service unavailable"
        ) from None