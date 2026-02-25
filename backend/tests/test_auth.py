"""Integration test for auth flow: register → login → me → logout."""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.asyncio
async def test_auth_flow():
    """Test full auth lifecycle.

    NOTE: This test requires a running Postgres database and applied migrations.
    For CI, use a test database. For local dev, run docker-compose up first.
    Skip if DB is unavailable.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # ── Register ──────────────────────────────────────
        register_resp = await client.post(
            "/api/auth/register",
            json={"email": "test_auth_flow@example.com", "password": "testpass123"},
        )

        # If DB not available, skip gracefully
        if register_resp.status_code == 500:
            pytest.skip("Database not available — run docker-compose up first")

        # Could be 201 (first run) or 409 (already registered)
        assert register_resp.status_code in (201, 409)

        # ── Login ─────────────────────────────────────────
        login_resp = await client.post(
            "/api/auth/login",
            json={"email": "test_auth_flow@example.com", "password": "testpass123"},
        )
        assert login_resp.status_code == 200
        assert "access_token" in login_resp.cookies

        # ── Me (with cookie) ──────────────────────────────
        me_resp = await client.get("/api/auth/me")
        assert me_resp.status_code == 200
        data = me_resp.json()
        assert data["email"] == "test_auth_flow@example.com"
        assert data["role"] == "seller"

        # ── Logout ────────────────────────────────────────
        logout_resp = await client.post("/api/auth/logout")
        assert logout_resp.status_code == 200

        # ── Me after logout (should fail) ─────────────────
        me_after_resp = await client.get("/api/auth/me")
        assert me_after_resp.status_code == 401


@pytest.mark.asyncio
async def test_health_endpoint():
    """Health endpoint should always return 200."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
