import uuid
from typing import List, Optional
from fastapi import UploadFile
from ..core.config import settings
from ..core.s3 import get_s3_client

class S3Service:
    def __init__(self):
        self.bucket_name = settings.MINIO_BUCKET_NAME

    async def ensure_bucket_exists(self):
        async with get_s3_client() as s3:
            try:
                await s3.head_bucket(Bucket=self.bucket_name)
            except:
                await s3.create_bucket(Bucket=self.bucket_name)
                # Set public-read policy
                policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {"AWS": ["*"]},
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{self.bucket_name}/*"]
                        }
                    ]
                }
                import json
                await s3.put_bucket_policy(Bucket=self.bucket_name, Policy=json.dumps(policy))

    async def upload_file(self, file: UploadFile) -> str:
        file_extension = file.filename.split(".")[-1]
        file_key = f"{uuid.uuid4()}.{file_extension}"
        
        async with get_s3_client() as s3:
            await s3.put_object(
                Bucket=self.bucket_name,
                Key=file_key,
                Body=await file.read(),
                ContentType=file.content_type
            )
        return file_key

    async def delete_file(self, file_key: str):
        async with get_s3_client() as s3:
            try:
                await s3.delete_object(Bucket=self.bucket_name, Key=file_key)
            except:
                pass # Or log error

    def get_file_url(self, file_key: str) -> str:
        # Construct the URL based on settings
        return f"{settings.MINIO_PUBLIC_URL}/{file_key}"

s3_service = S3Service()
