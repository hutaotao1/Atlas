# Atlas — Personal Travel Archive

Private-first personal travel GIS with a designed dark vector map and self-hosted media archive.

## Run locally
1. Copy `.env.example` to `.env`; replace both placeholder secrets.
2. Run `docker compose up --build -d`.
3. Open http://localhost:8080. API health: http://localhost:8000/api/health

Ports bind to localhost. Do not expose publicly until HTTPS, proper user accounts, backups and access-control hardening are implemented.

## MVP
- MapLibre GL JS with OpenFreeMap dark vector tiles (no satellite imagery).
- FastAPI health and authenticated media upload/list endpoints.
- SHA-256 duplicate detection and basic photo capture-time extraction.
- PostgreSQL + PostGIS and persistent local media storage.
- Docker Compose and GitHub Actions syntax check.

Not implemented yet: recursive/resumable folder import, full EXIF GPS/HEIC/video metadata, video posters, GPX matching, multi-user login, sharing and AI features.

Never commit personal media, `.env`, credentials or database volumes. Originals are private by default.
