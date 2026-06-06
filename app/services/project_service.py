from math import ceil
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.place import Place
from app.models.project import Project
from app.schemas.place import PlaceCreate, PlaceUpdate
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.art_institute import get_artwork

MAX_PLACES_PER_PROJECT = 10


# ─────────────────────────── Projects ───────────────────────────

def get_projects(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    is_completed: Optional[bool] = None,
) -> dict:
    query = db.query(Project)
    if is_completed is not None:
        query = query.filter(Project.is_completed == is_completed)

    total = query.count()
    projects = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for p in projects:
        items.append({
            **{c.name: getattr(p, c.name) for c in p.__table__.columns},
            "place_count": len(p.places),
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": ceil(total / page_size) if total else 0,
    }


def get_project_or_404(db: Session, project_id: int) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


async def create_project(db: Session, data: ProjectCreate) -> Project:
    if data.places and len(data.places) > MAX_PLACES_PER_PROJECT:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"A project can have at most {MAX_PLACES_PER_PROJECT} places",
        )

    project = Project(
        name=data.name,
        description=data.description,
        start_date=data.start_date,
    )
    db.add(project)
    db.flush() 

    if data.places:
        seen_external_ids = set()
        for place_data in data.places:
            if place_data.external_id in seen_external_ids:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Duplicate external_id {place_data.external_id} in request",
                )
            seen_external_ids.add(place_data.external_id)
            await _add_place_to_project(db, project, place_data.external_id, commit=False)

    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project_id: int, data: ProjectUpdate) -> Project:
    project = get_project_or_404(db, project_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    project = get_project_or_404(db, project_id)
    visited = any(p.is_visited for p in project.places)
    if visited:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a project that has visited places",
        )
    db.delete(project)
    db.commit()


# ─────────────────────────── Places ───────────────────────────

def get_places(db: Session, project_id: int) -> List[Place]:
    get_project_or_404(db, project_id)
    return db.query(Place).filter(Place.project_id == project_id).all()


def get_place_or_404(db: Session, project_id: int, place_id: int) -> Place:
    get_project_or_404(db, project_id)
    place = (
        db.query(Place)
        .filter(Place.id == place_id, Place.project_id == project_id)
        .first()
    )
    if not place:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Place not found")
    return place


async def _add_place_to_project(
    db: Session, project: Project, external_id: int, commit: bool = True
) -> Place:
   
    existing = (
        db.query(Place)
        .filter(Place.project_id == project.id, Place.external_id == external_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Place with external_id {external_id} already exists in this project",
        )

    
    current_count = db.query(Place).filter(Place.project_id == project.id).count()
    if current_count >= MAX_PLACES_PER_PROJECT:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Project already has the maximum of {MAX_PLACES_PER_PROJECT} places",
        )

    
    artwork = await get_artwork(external_id)
    if not artwork:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artwork with id {external_id} not found in Art Institute API",
        )

    place = Place(
        project_id=project.id,
        external_id=artwork["external_id"],
        title=artwork["title"],
        artist=artwork["artist"],
        image_url=artwork["image_url"],
    )
    db.add(place)

    if commit:
        db.commit()
        db.refresh(place)

    return place


async def add_place(db: Session, project_id: int, data: PlaceCreate) -> Place:
    project = get_project_or_404(db, project_id)
    return await _add_place_to_project(db, project, data.external_id)


def update_place(db: Session, project_id: int, place_id: int, data: PlaceUpdate) -> Place:
    place = get_place_or_404(db, project_id, place_id)
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(place, field, value)

    db.flush()

    
    project = place.project
    if all(p.is_visited for p in project.places):
        project.is_completed = True
    else:
        project.is_completed = False

    db.commit()
    db.refresh(place)
    return place
