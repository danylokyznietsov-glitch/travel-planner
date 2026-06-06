from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.place import PlaceCreate, PlaceResponse, PlaceUpdate
from app.services import project_service

router = APIRouter()


@router.get("", response_model=List[PlaceResponse], status_code=status.HTTP_200_OK)
def list_places(project_id: int, db: Session = Depends(get_db)):
    
    return project_service.get_places(db, project_id)


@router.get("/{place_id}", response_model=PlaceResponse, status_code=status.HTTP_200_OK)
def get_place(project_id: int, place_id: int, db: Session = Depends(get_db)):
    
    return project_service.get_place_or_404(db, project_id, place_id)


@router.post("", response_model=PlaceResponse, status_code=status.HTTP_201_CREATED)
async def add_place(project_id: int, data: PlaceCreate, db: Session = Depends(get_db)):
    
    return await project_service.add_place(db, project_id, data)


@router.patch("/{place_id}", response_model=PlaceResponse, status_code=status.HTTP_200_OK)
def update_place(
    project_id: int, place_id: int, data: PlaceUpdate, db: Session = Depends(get_db)
):
   
    return project_service.update_place(db, project_id, place_id, data)
