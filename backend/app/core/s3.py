import aioboto3
from .config import settings

session = aioboto3.Session()

def get_s3_client():
    return session.client(
        "s3",
        endpoint_url=f"http://{settings.MINIO_ENDPOINT}" if not settings.MINIO_ENDPOINT.startswith("http") else settings.MINIO_ENDPOINT,
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        use_ssl=settings.MINIO_SECURE,
        region_name="us-east-1", # MinIO doesn't care much about region but boto3 might
    )
