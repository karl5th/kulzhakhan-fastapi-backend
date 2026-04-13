import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_root(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]

@pytest.mark.asyncio
async def test_admin_access_unauthorized(client: AsyncClient):
    response = await client.get("/api/admin/artworks")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_admin_invalid_token(client: AsyncClient):
    response = await client.get("/api/admin/artworks", headers={"Authorization": "Bearer invalid"})
    assert response.status_code == 401
