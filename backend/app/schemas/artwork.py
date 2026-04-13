from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime
import uuid

class ArtworkBase(BaseModel):
    title_kz: str = Field(..., max_length=255)
    title_ru: str = Field(..., max_length=255)
    title_en: str = Field(..., max_length=255)
    year: int
    size: str = Field(..., max_length=100)
    description_kz: str
    description_ru: str
    description_en: str

class ArtworkCreate(ArtworkBase):
    pass

class ArtworkUpdate(ArtworkBase):
    title_kz: Optional[str] = Field(None, max_length=255)
    title_ru: Optional[str] = Field(None, max_length=255)
    title_en: Optional[str] = Field(None, max_length=255)
    year: Optional[int] = None
    size: Optional[str] = Field(None, max_length=100)
    description_kz: Optional[str] = None
    description_ru: Optional[str] = None
    description_en: Optional[str] = None

class ArtworkResponse(ArtworkBase):
    id: uuid.UUID
    main_image_key: str
    image_urls: List[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
