import uuid
from typing import List, Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.db import get_db
from ..dependencies.auth import get_current_user
from ..schemas.artwork import ArtworkResponse, ArtworkCreate, ArtworkUpdate
from ..services.artwork_service import artwork_service
from ..models.user import User

router = APIRouter(prefix="/api/admin/artworks", tags=["admin-artworks"])

@router.get("", response_model=List[ArtworkResponse])
async def list_artworks_admin(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * limit
    return await artwork_service.get_artworks(db, skip=skip, limit=limit)

@router.get("/{artwork_id}", response_model=ArtworkResponse)
async def get_artwork_admin(
    artwork_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    artwork = await artwork_service.get_artwork(db, artwork_id)
    if not artwork:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artwork not found")
    return artwork

@router.post("", response_model=ArtworkResponse, status_code=status.HTTP_201_CREATED)
async def create_artwork(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    title_kz: str = Form(...),
    title_ru: str = Form(...),
    title_en: str = Form(...),
    year: int = Form(...),
    size: str = Form(...),
    description_kz: str = Form(...),
    description_ru: str = Form(...),
    description_en: str = Form(...),
    images: List[UploadFile] = File(...)
):
    artwork_in = ArtworkCreate(
        title_kz=title_kz,
        title_ru=title_ru,
        title_en=title_en,
        year=year,
        size=size,
        description_kz=description_kz,
        description_ru=description_ru,
        description_en=description_en
    )
    return await artwork_service.create_artwork(db, artwork_in, images)

@router.put("/{artwork_id}", response_model=ArtworkResponse)
async def update_artwork(
    artwork_id: uuid.UUID,
    artwork_in: ArtworkUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    artwork = await artwork_service.update_artwork(db, artwork_id, artwork_in)
    if not artwork:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artwork not found")
    return artwork

@router.delete("/{artwork_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_artwork(
    artwork_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    success = await artwork_service.delete_artwork(db, artwork_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artwork not found")
    return None
