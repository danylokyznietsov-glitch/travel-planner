import time
from typing import Dict, Optional, Tuple

import httpx

from app.core.config import settings


_cache: Dict[int, Tuple[dict, float]] = {}


def _is_cache_valid(timestamp: float) -> bool:
    return (time.time() - timestamp) < settings.CACHE_TTL_SECONDS


async def get_artwork(external_id: int) -> Optional[dict]:
    
    
    if external_id in _cache:
        data, ts = _cache[external_id]
        if _is_cache_valid(ts):
            return data

    url = f"{settings.ART_INSTITUTE_BASE_URL}/artworks/{external_id}"
    params = {"fields": "id,title,artist_display,image_id,api_link"}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)

        if response.status_code == 404:
            return None
        response.raise_for_status()

        raw = response.json().get("data", {})
        if not raw:
            return None

        image_id = raw.get("image_id")
        normalized = {
            "external_id": raw["id"],
            "title": raw.get("title") or "Untitled",
            "artist": raw.get("artist_display"),
            "image_url": (
                f"https://www.artic.edu/iiif/2/{image_id}/full/843,/0/default.jpg"
                if image_id
                else None
            ),
        }

        
        _cache[external_id] = (normalized, time.time())
        return normalized

    except httpx.HTTPStatusError:
        return None
    except httpx.RequestError:
        raise RuntimeError("Unable to reach Art Institute API. Please try again later.")


async def search_artworks(query: str, limit: int = 10, page: int = 1) -> dict:
    
    url = f"{settings.ART_INSTITUTE_BASE_URL}/artworks/search"
    params = {
        "q": query,
        "limit": limit,
        "page": page,
        "fields": "id,title,artist_display,image_id",
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()

    data = response.json()
    results = []
    for item in data.get("data", []):
        image_id = item.get("image_id")
        results.append({
            "external_id": item["id"],
            "title": item.get("title") or "Untitled",
            "artist": item.get("artist_display"),
            "image_url": (
                f"https://www.artic.edu/iiif/2/{image_id}/full/843,/0/default.jpg"
                if image_id
                else None
            ),
        })

    return {
        "results": results,
        "total": data.get("pagination", {}).get("total", 0),
        "page": page,
        "limit": limit,
    }
