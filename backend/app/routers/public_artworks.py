import uuid
from typing import List, Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.db import get_db
from ..schemas.artwork import ArtworkResponse
from ..services.artwork_service import artwork_service

router = APIRouter(prefix="/api/artworks", tags=["artworks"])

@router.get("", response_model=List[ArtworkResponse])
async def list_artworks(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * limit
    return await artwork_service.get_artworks(db, skip=skip, limit=limit)

@router.get("/{artwork_id}", response_model=ArtworkResponse)
async def get_artwork(
    artwork_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    artwork = await artwork_service.get_artwork(db, artwork_id)
    if not artwork:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artwork not found")
    return artwork
