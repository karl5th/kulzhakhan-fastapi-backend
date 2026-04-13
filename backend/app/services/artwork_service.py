import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc, update, delete
from fastapi import UploadFile, HTTPException, status

from ..models.artwork import Artwork
from ..schemas.artwork import ArtworkCreate, ArtworkUpdate
from .s3_service import s3_service

class ArtworkService:
    async def get_artworks(
        self, db: AsyncSession, skip: int = 0, limit: int = 20
    ) -> List[Artwork]:
        query = select(Artwork).order_by(desc(Artwork.year)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_artwork(self, db: AsyncSession, artwork_id: uuid.UUID) -> Optional[Artwork]:
        result = await db.execute(select(Artwork).where(Artwork.id == artwork_id))
        return result.scalar_one_or_none()

    async def create_artwork(
        self, db: AsyncSession, artwork_in: ArtworkCreate, images: List[UploadFile]
    ) -> Artwork:
        if not (1 <= len(images) <= 5):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Between 1 and 5 images are required"
            )

        image_keys = []
        try:
            for image in images:
                # Check file size (15MB limit)
                content = await image.read()
                if len(content) > 15 * 1024 * 1024:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"File {image.filename} exceeds 15MB limit"
                    )
                await image.seek(0) # Reset file pointer after reading content length
                
                key = await s3_service.upload_file(image)
                image_keys.append(key)
        except Exception as e:
            # Cleanup already uploaded images if one fails
            for key in image_keys:
                await s3_service.delete_file(key)
            raise e

        image_urls = [s3_service.get_file_url(key) for key in image_keys]
        
        db_artwork = Artwork(
            **artwork_in.model_dump(),
            main_image_key=image_keys[0],
            image_urls=image_urls
        )
        db.add(db_artwork)
        await db.commit()
        await db.refresh(db_artwork)
        return db_artwork

    async def update_artwork(
        self, db: AsyncSession, artwork_id: uuid.UUID, artwork_in: ArtworkUpdate
    ) -> Optional[Artwork]:
        db_artwork = await self.get_artwork(db, artwork_id)
        if not db_artwork:
            return None

        update_data = artwork_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_artwork, field, value)
        
        await db.commit()
        await db.refresh(db_artwork)
        return db_artwork

    async def delete_artwork(self, db: AsyncSession, artwork_id: uuid.UUID) -> bool:
        db_artwork = await self.get_artwork(db, artwork_id)
        if not db_artwork:
            return False

        # Delete images from S3
        # Extract keys from URLs or use the stored main_image_key and others?
        # Actually, it's better to store all keys if we have multiple. 
        # For now, let's assume keys can be extracted from URLs or we store them.
        # Let's refine the model to store keys properly or extract from URL.
        # Since URLs are constructed as settings.MINIO_PUBLIC_URL + key, we can reverse it.
        
        for url in db_artwork.image_urls:
            key = url.split("/")[-1]
            await s3_service.delete_file(key)

        await db.execute(delete(Artwork).where(Artwork.id == artwork_id))
        await db.commit()
        return True

artwork_service = ArtworkService()
