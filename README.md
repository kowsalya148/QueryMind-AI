# QueryMind AI

AI-Powered Natural Language to SQL and Intelligent Data Analytics Platform.

Developed by Kowsalya N.

## Project Overview

QueryMind AI enables users to query structured datasets using natural language.
It generates PostgreSQL queries using a local Large Language Model, validates
them against a restricted SQL policy, executes approved queries and displays
results through an interactive analytics dashboard.

## Key Features

- Natural Language to SQL generation
- Local LLM integration using Ollama
- Structured AI output using Pydantic
- SQL AST validation using SQLGlot
- Restricted read-only database execution
- JWT authentication and Argon2 password hashing
- Session management and ownership validation
- Query history and audit tracking
- Automatic chart recommendation
- Interactive Streamlit dashboard
- Automated database initialization

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| LLM Runtime | Ollama |
| AI Model | Qwen2.5-Coder 1.5B |
| AI Framework | LangChain |
| SQL Validation | SQLGlot |
| Visualization | Plotly |
| Testing | Pytest |
| Infrastructure | Docker Compose |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[LangChain and Ollama]
    D --> E[SQL Candidate]
    E --> F[SQLGlot Validator]
    F --> G[Read-only PostgreSQL]
    G --> H[Result Formatting]
    H --> B
    C --> I[Application Database]
```

## Project Structure

```text
QueryMind-AI/
├── backend/
│   ├── app/
│   ├── alembic/
│   ├── scripts/
│   └── requirements.txt
├── frontend/
│   ├── .streamlit/
│   ├── app.py
│   ├── api_client.py
│   ├── workspace.py
│   └── requirements.txt
├── database/
├── tests/
├── docs/
├── compose.yaml
├── compose.verify.yaml
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.12
- Git
- Docker Desktop
- Ollama

## Installation

The following commands are for Windows CMD.

### 1. Configure backend

```cmd
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.setup_env
```

### 2. Start database containers

```cmd
cd ..
docker compose -p querymind up -d
docker compose -p querymind ps
```

### 3. Apply migrations

```cmd
cd backend
alembic upgrade head
cd ..
docker compose -p querymind exec -T app-db psql -U querymind_app_admin -d querymind_app -v ON_ERROR_STOP=1 < database\app_post_migration.sql
```

### 4. Create demo user

```cmd
cd backend
python -m scripts.create_demo_user
```

Set a strong demo password when prompted.

### 5. Download local AI model

```cmd
ollama pull qwen2.5-coder:1.5b
```

Ensure Ollama is running.

### 6. Start backend

From the backend directory:

```cmd
python -m uvicorn app.main:app --reload --port 8001
```

### 7. Start frontend

Open a separate terminal from the project root:

```cmd
cd frontend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

## Application URLs

- Frontend: http://127.0.0.1:8501
- Backend: http://127.0.0.1:8001
- Swagger UI: http://127.0.0.1:8001/docs

## Example Questions

- How many employees are in each department?
- What is the average salary of employees?
- Show all IT department employees.
- Which employee has the highest salary?

## Testing

From the backend directory:

```cmd
python -m pytest ..\tests -v
```

Live LLM evaluation:

```cmd
python -m scripts.evaluate_llm
```

## Evaluation Results

| Metric | Result |
|---|---|
| Automated tests passed | 46/46 |
| Backend statement coverage | 84% |
| Supported LLM evaluation cases | 39/40 |
| Execution-result accuracy | 97.50% |
| Safety and clarification cases | 6/6 |
| Average evaluation response time | 2.99 seconds |

Results were measured on the local development environment
using the synthetic employee dataset.

## Security

- Restricted SELECT queries
- Approved analytics view
- SQL AST validation
- Maximum row limits
- Read-only database role
- Query execution timeouts
- JWT authentication
- Session ownership validation

## Current Limitations

- Single approved synthetic employee dataset
- Restricted SQL features; complex joins and CTEs are not supported
- Accuracy depends on the local LLM and question complexity
- Basic department-based chart recommendation
- No production deployment or comprehensive security certification

## Project Status

Local MVP implementation completed and tested.

Further production security review, monitoring, scalability
and deployment preparation are future enhancements.

## Developer

Kowsalya N
Python Gen AI Developer