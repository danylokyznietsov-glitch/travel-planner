from fastapi import APIRouter, Query, status

from app.services.art_institute import search_artworks

router = APIRouter()


@router.get("/search", status_code=status.HTTP_200_OK)
async def search(
    q: str = Query(..., min_length=1, description="Search term"),
    limit: int = Query(10, ge=1, le=50),
    page: int = Query(1, ge=1),
):
    
    return await search_artworks(q, limit=limit, page=page)
