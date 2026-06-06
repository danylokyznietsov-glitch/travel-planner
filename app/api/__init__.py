from fastapi import APIRouter

from app.api.projects import router as projects_router
from app.api.places import router as places_router
from app.api.artworks import router as artworks_router

api_router = APIRouter()
api_router.include_router(projects_router, prefix="/projects", tags=["Projects"])
api_router.include_router(places_router, prefix="/projects/{project_id}/places", tags=["Places"])
api_router.include_router(artworks_router, prefix="/artworks", tags=["Artworks"])