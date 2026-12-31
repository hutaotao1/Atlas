CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TABLE IF NOT EXISTS atlas_users (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 display_name TEXT NOT NULL DEFAULT 'Atlas Owner',
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO atlas_users(id,display_name)
VALUES ('00000000-0000-4000-8000-000000000001','Atlas Local Owner')
ON CONFLICT (id) DO NOTHING;
CREATE TABLE IF NOT EXISTS trips (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id UUID NOT NULL REFERENCES atlas_users(id) ON DELETE CASCADE,
 title TEXT NOT NULL, description TEXT, start_date DATE, end_date DATE,
 visibility TEXT NOT NULL DEFAULT 'private'
 CHECK (visibility IN ('private','unlisted','public')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS media_assets (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id UUID NOT NULL REFERENCES atlas_users(id) ON DELETE CASCADE,
 trip_id UUID REFERENCES trips(id) ON DELETE SET NULL,
 media_type TEXT NOT NULL CHECK(media_type IN ('photo','video','other')),
 original_filename TEXT NOT NULL, storage_key TEXT NOT NULL UNIQUE,
 mime_type TEXT, file_size_bytes BIGINT NOT NULL CHECK(file_size_bytes>=0),
 sha256 CHAR(64) NOT NULL, captured_at TIMESTAMPTZ,
 original_latitude DOUBLE PRECISION, original_longitude DOUBLE PRECISION,
 location GEOGRAPHY(POINT,4326),
 location_source TEXT NOT NULL DEFAULT 'unknown',
 exif_json JSONB NOT NULL DEFAULT '{}'::jsonb,
 visibility TEXT NOT NULL DEFAULT 'private'
 CHECK(visibility IN ('private','unlisted','public')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(user_id,sha256)
);
CREATE INDEX IF NOT EXISTS media_location_gix ON media_assets USING GIST(location);
CREATE INDEX IF NOT EXISTS media_user_date_idx ON media_assets(user_id,captured_at DESC);
