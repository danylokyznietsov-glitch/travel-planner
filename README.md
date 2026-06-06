# Travel Planner API

A RESTful API for managing travel projects and places, built with FastAPI and SQLite, integrated with the [Art Institute of Chicago API](https://api.artic.edu/docs/).

---

## Tech Stack

- **FastAPI** – web framework
- **SQLAlchemy** – ORM
- **SQLite** – database (zero config)
- **httpx** – async HTTP client for Art Institute API
- **Pydantic v2** – request/response validation


---

## Quick Start

### Local (without Docker)

```bash
# 1. Clone and enter the repo
git clone <your-repo-url>
cd travel_planner

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # Linux/macOS
venv\Scripts\activate          # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment variables
cp .env.example .env

# 5. Run the server
uvicorn app.main:app --reload
```

API available at: http://localhost:8000  
Interactive docs: http://localhost:8000/docs

---



## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./travel_planner.db` | SQLAlchemy DB connection string |
| `ART_INSTITUTE_BASE_URL` | `https://api.artic.edu/api/v1` | Art Institute API base URL |
| `CACHE_TTL_SECONDS` | `300` | TTL for artwork cache (seconds) |

---

## API Endpoints

### Projects

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/projects` | List projects (paginated, filterable) |
| `POST` | `/api/v1/projects` | Create project (optionally with places) |
| `GET` | `/api/v1/projects/{id}` | Get single project |
| `PATCH` | `/api/v1/projects/{id}` | Update project |
| `DELETE` | `/api/v1/projects/{id}` | Delete project |

**Query params for GET /projects:**
- `page` (int, default 1)
- `page_size` (int, default 10)
- `is_completed` (bool, optional)

### Places

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/projects/{id}/places` | List places in project |
| `POST` | `/api/v1/projects/{id}/places` | Add place to project |
| `GET` | `/api/v1/projects/{id}/places/{place_id}` | Get single place |
| `PATCH` | `/api/v1/projects/{id}/places/{place_id}` | Update notes / mark visited |

### Artworks (Art Institute search)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/artworks/search?q=monet` | Search artworks by name |

---

## Example Requests

### Create a project with places
```json
POST /api/v1/projects
{
  "name": "Chicago Art Trip",
  "description": "My first trip to Chicago",
  "start_date": "2025-06-01",
  "places": [
    {"external_id": 27992},
    {"external_id": 111628}
  ]
}
```

### Add a place to an existing project
```json
POST /api/v1/projects/1/places
{
  "external_id": 27992
}
```

### Mark a place as visited with notes
```json
PATCH /api/v1/projects/1/places/1
{
  "notes": "Absolutely stunning painting!",
  "is_visited": true
}
```

---

## Business Logic

- A project can have **1–10 places** maximum
- The **same artwork cannot be added twice** to the same project
- A project **cannot be deleted** if any of its places are marked as visited
- When **all places** in a project are marked as visited, the project is **automatically marked as completed**
- Art Institute artworks are **validated** before saving (404 if not found)
- Artwork API responses are **cached in memory** for `CACHE_TTL_SECONDS` to reduce external calls

---

## Postman Collection

Import `Travel_Planner.postman_collection.json` from the repo root into Postman, or use the auto-generated OpenAPI docs at `/docs`.
