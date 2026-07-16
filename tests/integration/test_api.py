"""Integration tests for the POST /flames API endpoint (T3.3).

Uses httpx.AsyncClient with the FastAPI test client so no live server needed.
The conftest forces USE_SIMULATOR=true so no QPU is hit.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from backend.main import app


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


async def test_flames_returns_valid_response(client):
    r = await client.post("/flames", json={"name1": "Alice", "name2": "Bob"})
    assert r.status_code == 200
    data = r.json()
    assert "tier" in data
    assert "score_pct" in data
    assert "distribution" in data
    assert "shots" in data
    assert data["shots"] == 8192
    assert 0.0 <= data["score_pct"] <= 100.0


async def test_same_names_same_tier(client):
    """Determinism check: same names → same tier on two consecutive calls."""
    payload = {"name1": "Eleanor", "name2": "Theodore"}
    r1 = await client.post("/flames", json=payload)
    r2 = await client.post("/flames", json=payload)
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json()["tier"] == r2.json()["tier"]
    # The real determinism guarantee is at the tier level, not exact score_pct.
    # Aer simulator shot noise can vary score_pct by up to ~2% between runs.
    assert abs(r1.json()["score_pct"] - r2.json()["score_pct"]) < 2.0


async def test_tier_is_valid_label(client):
    valid_tiers = {
        "Arch Nemesis", "Enemies", "Passers-by",
        "Close Friends", "Has a Chance", "Lovers",
        "Soulmates", "God's Plan",
    }
    r = await client.post("/flames", json={"name1": "Grace", "name2": "Henry"})
    assert r.status_code == 200
    assert r.json()["tier"] in valid_tiers


async def test_empty_name1_gives_422(client):
    r = await client.post("/flames", json={"name1": "", "name2": "Bob"})
    assert r.status_code == 422


async def test_empty_name2_gives_422(client):
    r = await client.post("/flames", json={"name1": "Alice", "name2": ""})
    assert r.status_code == 422


async def test_name_with_digits_gives_422(client):
    r = await client.post("/flames", json={"name1": "Alice123", "name2": "Bob"})
    assert r.status_code == 422


async def test_name_too_long_gives_422(client):
    long_name = "A" * 101
    r = await client.post("/flames", json={"name1": long_name, "name2": "Bob"})
    assert r.status_code == 422


async def test_whitespace_only_name_gives_422(client):
    r = await client.post("/flames", json={"name1": "   ", "name2": "Bob"})
    assert r.status_code == 422


async def test_distribution_sums_to_shots(client):
    r = await client.post("/flames", json={"name1": "Maya", "name2": "Rohan"})
    assert r.status_code == 200
    data = r.json()
    total = sum(data["distribution"].values())
    assert total == data["shots"]
