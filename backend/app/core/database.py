from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Application database engine
app_engine = create_engine(
    settings.APP_DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    connect_args={"connect_timeout": 5}
)


# Read-only analytics database engine
analytics_engine = create_engine(
    settings.ANALYTICS_DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    connect_args={"connect_timeout": 5}
)


# Application database session factory
AppSessionLocal = sessionmaker(
    bind=app_engine,
    autoflush=False,
    expire_on_commit=False
)


def get_app_db():
    db = AppSessionLocal()

    try:
        yield db
    finally:
        db.close()