import os

import httpx


API_BASE_URL = os.getenv(
    "QUERYMIND_API_URL",
    "http://127.0.0.1:8001/api/v1"
).rstrip("/")


class APIError(Exception):

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


def api_request(
    method,
    endpoint,
    token=None,
    data=None,
    params=None
):

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:

        response = httpx.request(
            method=method,
            url=f"{API_BASE_URL}{endpoint}",
            headers=headers,
            json=data,
            params=params,
            timeout=httpx.Timeout(
                150.0,
                connect=5.0
            )
        )

    except httpx.RequestError:

        raise APIError(
            "Unable to connect to QueryMind AI backend."
        ) from None

    if response.status_code == 401:

        raise APIError(
            "Invalid credentials or expired session.",
            401
        )

    if response.status_code == 403:
        raise APIError("Access denied.", 403)

    if response.status_code == 404:
        raise APIError("Resource not found.", 404)

    if response.status_code >= 400:

        raise APIError(
            "Request could not be completed.",
            response.status_code
        )

    if response.status_code == 204:
        return None

    return response.json()