import secrets
from uuid import UUID, uuid4

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import delete, select

from app.main import app
from app.core.database import AppSessionLocal

from app.models.user import User
from app.models.audit_event import AuditEvent

from app.auth.security import hash_password

from app.api import queries as query_api


@pytest.fixture(scope="module")
def client():

    with TestClient(app) as test_client:

        yield test_client


@pytest.fixture(scope="module")
def accounts():

    password = secrets.token_urlsafe(24)

    created_accounts = {}

    with AppSessionLocal() as db:

        for name in ["a", "b"]:

            user = User(
                email=f"test-{uuid4().hex}@example.com",
                password_hash=hash_password(password),
                role="analyst"
            )

            db.add(user)
            db.flush()

            created_accounts[name] = {
                "id": user.id,
                "email": user.email,
                "password": password
            }

        db.commit()

    try:

        yield created_accounts

    finally:

        # Delete only accounts created by these tests
        with AppSessionLocal() as db:

            db.execute(
                delete(User).where(
                    User.id.in_([
                        account["id"]
                        for account in created_accounts.values()
                    ])
                )
            )

            db.commit()


@pytest.fixture(scope="module")
def headers(client, accounts):

    auth_headers = {}

    for name, account in accounts.items():

        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": account["email"],
                "password": account["password"]
            }
        )

        assert response.status_code == 200

        token = response.json()["access_token"]

        auth_headers[name] = {
            "Authorization": f"Bearer {token}"
        }

    return auth_headers


@pytest.fixture
def owned_session(client, headers):

    response = client.post(
        "/api/v1/sessions",
        headers=headers["a"],
        json={
            "title": "Integration Test Session"
        }
    )

    assert response.status_code == 201

    return response.json()["id"]
def test_login_success(client, accounts):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": accounts["a"]["email"],
            "password": accounts["a"]["password"]
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_invalid_password(client, accounts):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": accounts["a"]["email"],
            "password": "incorrect-password"
        }
    )

    assert response.status_code == 401


def test_unauthenticated_profile(client):

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_invalid_token(client):

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401
def test_owned_session(
    client,
    headers,
    owned_session
):

    response = client.get(
        f"/api/v1/sessions/{owned_session}",
        headers=headers["a"]
    )

    assert response.status_code == 200
    assert response.json()["id"] == owned_session


def test_session_list_isolation(
    client,
    headers,
    owned_session
):

    response = client.get(
        "/api/v1/sessions",
        headers=headers["b"]
    )

    assert response.status_code == 200

    session_ids = [
        item["id"]
        for item in response.json()["results"]
    ]

    assert owned_session not in session_ids


def test_cross_user_session_access(
    client,
    headers,
    owned_session
):

    response = client.get(
        f"/api/v1/sessions/{owned_session}",
        headers=headers["b"]
    )

    assert response.status_code == 404


def test_cross_user_session_deletion(
    client,
    headers,
    owned_session
):

    response = client.delete(
        f"/api/v1/sessions/{owned_session}",
        headers=headers["b"]
    )

    assert response.status_code == 404


def test_cross_user_query_submission(
    client,
    headers,
    owned_session,
    monkeypatch
):

    def forbidden_pipeline(question):

        pytest.fail(
            "Unauthorized query reached the AI pipeline"
        )

    monkeypatch.setattr(
        query_api,
        "process_question",
        forbidden_pipeline
    )

    response = client.post(
        "/api/v1/queries",
        headers=headers["b"],
        json={
            "session_id": owned_session,
            "question": "What is the average salary?"
        }
    )

    assert response.status_code == 404


def test_delete_own_session(
    client,
    headers,
    owned_session
):

    response = client.delete(
        f"/api/v1/sessions/{owned_session}",
        headers=headers["a"]
    )

    assert response.status_code == 204
def test_query_persistence(
    client,
    headers,
    accounts,
    owned_session,
    monkeypatch
):

    monkeypatch.setattr(
        query_api,
        "process_question",
        lambda question: {
            "status": "succeeded",
            "sql": (
                "SELECT AVG(salary) AS average_salary "
                "FROM analytics.employee_metrics LIMIT 500"
            ),
            "columns": ["average_salary"],
            "rows": [["45000.00"]],
            "row_count": 1,
            "row_limit_reached": False,
            "elapsed_ms": 25
        }
    )

    response = client.post(
        "/api/v1/queries",
        headers=headers["a"],
        json={
            "session_id": owned_session,
            "question": "What is the average salary?"
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "succeeded"
    assert result["row_count"] == 1
    assert "45,000" in result["answer"]

    query_id = result["query_id"]

    # Verify saved query
    history = client.get(
        f"/api/v1/queries/{query_id}",
        headers=headers["a"]
    )

    assert history.status_code == 200
    assert history.json()["status"] == "succeeded"

    # Verify cross-user query protection
    unauthorized = client.get(
        f"/api/v1/queries/{query_id}",
        headers=headers["b"]
    )

    assert unauthorized.status_code == 404

    # Verify session query history
    session_history = client.get(
        f"/api/v1/sessions/{owned_session}/queries",
        headers=headers["a"]
    )

    assert session_history.status_code == 200
    assert session_history.json()["count"] == 1

    # Verify cross-user history protection
    restricted_history = client.get(
        f"/api/v1/sessions/{owned_session}/queries",
        headers=headers["b"]
    )

    assert restricted_history.status_code == 404

    # Verify audit event persistence
    with AppSessionLocal() as db:

        event = db.scalar(
            select(AuditEvent).where(
                AuditEvent.run_id == UUID(query_id),
                AuditEvent.actor_id == accounts["a"]["id"]
            )
        )

        assert event is not None
        assert event.outcome == "succeeded"