from logging.config import fileConfig
from pathlib import Path

from dotenv import dotenv_values

from sqlalchemy import create_engine, pool
from sqlalchemy.engine import URL

from alembic import context

from app.models import Base


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name == "app_data"

    return True


def run_migrations_offline():
    raise RuntimeError(
        "Offline migrations are not configured for this project."
    )


def run_migrations_online():

    # Load environment variables from project root
    env_path = Path(__file__).resolve().parents[2] / ".env"

    env_config = dotenv_values(env_path)

    # Get application database administrator password
    password = env_config.get("APP_DB_ADMIN_PASSWORD")

    if not password:
        raise RuntimeError(
            "APP_DB_ADMIN_PASSWORD is missing from .env"
        )

    # Configure database connection URL
    database_url = URL.create(
        drivername="postgresql+psycopg",
        username="querymind_app_admin",
        password=password,
        host="127.0.0.1",
        port=5434,
        database="querymind_app"
    )

    # Create database engine
    connectable = create_engine(
        database_url,
        poolclass=pool.NullPool
    )

    try:
        with connectable.connect() as connection:

            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                include_name=include_name,
                version_table_schema="app_data",
                compare_type=True
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()

else:
    run_migrations_online()