import pytest
import io
import uuid
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock
from app.services.s3_service import s3_service

@pytest.fixture
def mock_s3():
    with patch("app.services.s3_service.s3_service.upload_file", new_callable=AsyncMock) as mock_upload, \
         patch("app.services.s3_service.s3_service.delete_file", new_callable=AsyncMock) as mock_delete, \
         patch("app.services.s3_service.s3_service.get_file_url") as mock_url:
        mock_upload.return_value = "test-key"
        mock_url.return_value = "http://test-url/test-key"
        yield mock_upload, mock_delete, mock_url

@pytest.mark.asyncio
async def test_create_artwork(client: AsyncClient, admin_headers: dict, mock_s3):
    mock_upload, _, _ = mock_s3
    
    # Create fake image
    file_content = b"fake image content"
    files = [("images", ("test.jpg", file_content, "image/jpeg"))]
    
    data = {
        "title_kz": "Title KZ",
        "title_ru": "Title RU",
        "title_en": "Title EN",
        "year": 2024,
        "size": "100x100",
        "description_kz": "Desc KZ",
        "description_ru": "Desc RU",
        "description_en": "Desc EN"
    }
    
    response = await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["title_kz"] == "Title KZ"
    assert len(res_data["image_urls"]) == 1
    assert res_data["image_urls"][0] == "http://test-url/test-key"
    mock_upload.assert_called_once()

@pytest.mark.asyncio
async def test_list_artworks_pagination(client: AsyncClient, admin_headers: dict, mock_s3):
    # Create 3 artworks
    for i in range(3):
        data = {
            "title_kz": f"T{i}", "title_ru": f"T{i}", "title_en": f"T{i}",
            "year": 2020 + i, "size": "S", "description_kz": "D", "description_ru": "D", "description_en": "D"
        }
        files = [("images", ("test.jpg", b"c", "image/jpeg"))]
        await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    
    response = await client.get("/api/artworks?page=1&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2
    
    response2 = await client.get("/api/artworks?page=2&limit=2")
    assert response2.status_code == 200
    assert len(response2.json()) == 1

@pytest.mark.asyncio
async def test_get_artwork_not_found(client: AsyncClient):
    random_id = uuid.uuid4()
    response = await client.get(f"/api/artworks/{random_id}")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_artwork_invalid_images_count(client: AsyncClient, admin_headers: dict):
    # Zero images
    data = {
        "title_kz": "Title KZ", "title_ru": "Title RU", "title_en": "Title EN",
        "year": 2024, "size": "100x100", "description_kz": "D", "description_ru": "D", "description_en": "D"
    }
    # FastAPI might complain if files is empty and it's required
    # Let's try sending more than 5
    files = [("images", (f"test{i}.jpg", b"c", "image/jpeg")) for i in range(6)]
    response = await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    assert response.status_code == 400
    assert "Between 1 and 5 images are required" in response.json()["detail"]

@pytest.mark.asyncio
async def test_create_artwork_file_too_large(client: AsyncClient, admin_headers: dict):
    data = {
        "title_kz": "T", "title_ru": "T", "title_en": "T",
        "year": 2024, "size": "S", "description_kz": "D", "description_ru": "D", "description_en": "D"
    }
    large_content = b"0" * (16 * 1024 * 1024) # 16MB
    files = [("images", ("large.jpg", large_content, "image/jpeg"))]
    response = await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    assert response.status_code == 400
    assert "exceeds 15MB limit" in response.json()["detail"]

@pytest.mark.asyncio
async def test_update_artwork(client: AsyncClient, admin_headers: dict, mock_s3):
    # First create
    data = {
        "title_kz": "T1", "title_ru": "T1", "title_en": "T1",
        "year": 2024, "size": "S", "description_kz": "D", "description_ru": "D", "description_en": "D"
    }
    files = [("images", ("test.jpg", b"c", "image/jpeg"))]
    create_res = await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    artwork_id = create_res.json()["id"]
    
    # Update
    update_data = {"title_kz": "Updated Title"}
    response = await client.put(f"/api/admin/artworks/{artwork_id}", json=update_data, headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["title_kz"] == "Updated Title"
    assert response.json()["title_ru"] == "T1" # remains same

@pytest.mark.asyncio
async def test_admin_list_artworks(client: AsyncClient, admin_headers: dict):
    response = await client.get("/api/admin/artworks", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_admin_get_artwork(client: AsyncClient, admin_headers: dict, mock_s3):
    # First create
    data = {
        "title_kz": "T1", "title_ru": "T1", "title_en": "T1",
        "year": 2024, "size": "S", "description_kz": "D", "description_ru": "D", "description_en": "D"
    }
    files = [("images", ("test.jpg", b"c", "image/jpeg"))]
    create_res = await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
    artwork_id = create_res.json()["id"]
    
    response = await client.get(f"/api/admin/artworks/{artwork_id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["id"] == artwork_id

@pytest.mark.asyncio
async def test_admin_get_artwork_not_found(client: AsyncClient, admin_headers: dict):
    random_id = uuid.uuid4()
    response = await client.get(f"/api/admin/artworks/{random_id}", headers=admin_headers)
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_update_artwork_not_found(client: AsyncClient, admin_headers: dict):
    random_id = uuid.uuid4()
    update_data = {"title_kz": "New"}
    response = await client.put(f"/api/admin/artworks/{random_id}", json=update_data, headers=admin_headers)
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_delete_artwork_not_found(client: AsyncClient, admin_headers: dict):
    random_id = uuid.uuid4()
    response = await client.delete(f"/api/admin/artworks/{random_id}", headers=admin_headers)
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_artwork_s3_failure_cleanup(client: AsyncClient, admin_headers: dict):
    # Mock upload to fail on second call
    with patch("app.services.s3_service.s3_service.upload_file", side_effect=[ "key1", Exception("S3 error")]) as mock_upload, \
         patch("app.services.s3_service.s3_service.delete_file", new_callable=AsyncMock) as mock_delete:
        
        data = {
            "title_kz": "T", "title_ru": "T", "title_en": "T",
            "year": 2024, "size": "S", "description_kz": "D", "description_ru": "D", "description_en": "D"
        }
        files = [
            ("images", ("test1.jpg", b"c1", "image/jpeg")),
            ("images", ("test2.jpg", b"c2", "image/jpeg"))
        ]
        
        with pytest.raises(Exception) as excinfo:
            await client.post("/api/admin/artworks", data=data, files=files, headers=admin_headers)
        
        # Verify cleanup called for key1
        mock_delete.assert_called_with("key1")
