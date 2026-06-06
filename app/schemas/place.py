from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PlaceCreate(BaseModel):
    external_id: int = Field(..., description="Art Institute artwork ID")


class PlaceUpdate(BaseModel):
    notes: Optional[str] = Field(None, max_length=2000)
    is_visited: Optional[bool] = None


class PlaceResponse(BaseModel):
    id: int
    project_id: int
    external_id: int
    title: str
    artist: Optional[str]
    image_url: Optional[str]
    notes: Optional[str]
    is_visited: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True