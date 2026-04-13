import pytest
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.config import Settings

def test_password_hashing():
    pwd = "secret-password"
    hashed = get_password_hash(pwd)
    assert verify_password(pwd, hashed)
    assert not verify_password("wrong", hashed)

def test_create_access_token():
    token = create_access_token("testuser")
    assert token is not None
    assert isinstance(token, str)

def test_settings_load():
    settings = Settings(DATABASE_URL="postgresql+asyncpg://user:pass@localhost/db", MINIO_ENDPOINT="minio:9000", MINIO_ACCESS_KEY="k", MINIO_SECRET_KEY="s")
    assert settings.PROJECT_NAME == "Artist Backend API"
