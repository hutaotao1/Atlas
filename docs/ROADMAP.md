# Atlas roadmap

## Foundation
- Dark MapLibre vector map, not satellite imagery.
- Docker Compose: web, FastAPI, PostGIS.
- Authenticated media upload, SHA-256 duplicate detection.
- Basic photo capture-time extraction.
- Local persistent media storage.

## Next milestones
1. Recursive folder importer with resumable jobs.
2. EXIF GPS, HEIC and video metadata/poster extraction.
3. GPX/KML import and timestamp-to-track matching.
4. Media thumbnails and map-linked photo/video markers.
5. Trip timeline and manual location review.
6. User accounts, ownership policies and secure sharing.
7. AI-assisted tags, summaries and natural-language search.

Principles: never modify originals; never infer exact GPS from image appearance; local-first; private by default.
