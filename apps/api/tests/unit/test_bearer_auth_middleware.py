"""OptionalBearerAuth middleware returns 401 JSON for missing or invalid tokens."""

from __future__ import annotations

from fastapi import FastAPI
from starlette.testclient import TestClient

from app.middleware.auth import OptionalBearerAuth

API_KEY = "test-secret-key-123"


def _client(api_key: str | None) -> TestClient:
    app = FastAPI()
    app.add_middleware(OptionalBearerAuth, api_key=api_key)

    @app.post("/mcp/")
    async def mcp() -> dict[str, str]:
        return {"ok": "true"}

    return TestClient(app)


def test_missing_bearer_token_returns_401():
    response = _client(API_KEY).post("/mcp/")
    assert response.status_code == 401
    assert response.json() == {"detail": "unauthorized"}


def test_wrong_bearer_token_returns_401():
    response = _client(API_KEY).post("/mcp/", headers={"Authorization": "Bearer wrong"})
    assert response.status_code == 401
    assert response.json() == {"detail": "unauthorized"}


def test_valid_bearer_token_passes_through():
    response = _client(API_KEY).post("/mcp/", headers={"Authorization": f"Bearer {API_KEY}"})
    assert response.status_code == 200
    assert response.json() == {"ok": "true"}


def test_open_access_when_no_key_is_configured():
    response = _client(None).post("/mcp/")
    assert response.status_code == 200
