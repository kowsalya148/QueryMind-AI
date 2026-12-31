from pathlib import Path
import secrets


def setup_environment():

    root = Path(__file__).resolve().parents[2]

    env_path = root / ".env"

    if env_path.exists():

        print("Existing .env file found.")
        print("No changes made.")
        return

    app_admin = secrets.token_hex(24)

    analytics_admin = secrets.token_hex(24)

    app_password = secrets.token_hex(24)

    reader_password = secrets.token_hex(24)

    token_secret = secrets.token_hex(32)

    content = f"""APP_NAME="QueryMind AI"
APP_VERSION=1.0.0
APP_ENV=development
DEBUG=false

APP_DB_ADMIN_PASSWORD={app_admin}
ANALYTICS_DB_ADMIN_PASSWORD={analytics_admin}

APP_DB_USER_PASSWORD={app_password}
ANALYTICS_DB_READER_PASSWORD={reader_password}

APP_DATABASE_URL=postgresql+psycopg://querymind_app:{app_password}@127.0.0.1:5434/querymind_app

ANALYTICS_DATABASE_URL=postgresql+psycopg://querymind_reader:{reader_password}@127.0.0.1:5435/querymind_analytics

LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5-coder:1.5b
LLM_BASE_URL=http://127.0.0.1:11434
LLM_TIMEOUT_SECONDS=120

MAX_QUERY_ROWS=500
QUERY_TIMEOUT_SECONDS=5
MAX_QUESTION_LENGTH=4000

TOKEN_SECRET={token_secret}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
"""

    with env_path.open("x", encoding="utf-8") as file:

        file.write(content)

    print("Environment configuration created successfully.")


if __name__ == "__main__":

    setup_environment()