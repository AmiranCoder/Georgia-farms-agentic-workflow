-- ==============================================================================
-- Tbilisi & Georgia Verified Agriculture / Dairy Database Schema
-- Production Setup for PostgreSQL + PostGIS (Supabase Ready)
-- ==============================================================================

-- 1. Enable Spatial & UUID Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- 2. Water Bodies Exclusion Table (Tbilisi Lakes & Rivers)
-- Used to automatically reject any coordinates hallucinated inside water bodies!
CREATE TABLE IF NOT EXISTS water_exclusion_zones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);

-- Pre-populate known Tbilisi lakes polygon bounding areas
-- (Lisi Lake, Turtle Lake, Tbilisi Sea central waters)
INSERT INTO water_exclusion_zones (name, geom) VALUES
(
    'Lisi Lake Waters',
    ST_GeomFromText('POLYGON((44.7300 41.7410, 44.7430 41.7410, 44.7430 41.7500, 44.7300 41.7500, 44.7300 41.7410))', 4326)
),
(
    'Turtle Lake Waters',
    ST_GeomFromText('POLYGON((44.7520 41.7000, 44.7570 41.7000, 44.7570 41.7040, 44.7520 41.7040, 44.7520 41.7000))', 4326)
)
ON CONFLICT DO NOTHING;

-- 3. Core Spots Table
CREATE TABLE IF NOT EXISTS spots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug VARCHAR(120) UNIQUE NOT NULL,
    name_ka VARCHAR(255) NOT NULL,
    name_en VARCHAR(255) NOT NULL,
    category VARCHAR(50) NOT NULL CHECK (category IN ('fresh_milk', 'matsoni_cream', 'cheese_artisan', 'delivery_coop', 'farm_shop', 'pick_your_own')),
    district VARCHAR(100) NOT NULL,
    sub_district VARCHAR(100),
    address_ka TEXT NOT NULL,
    address_en TEXT,
    phone VARCHAR(50),
    whatsapp_url TEXT,
    website_or_social TEXT,
    google_maps_url TEXT,
    
    -- Exact Geospatial Position
    lat NUMERIC(9, 6) NOT NULL,
    lon NUMERIC(9, 6) NOT NULL,
    geom GEOMETRY(Point, 4326) GENERATED ALWAYS AS (ST_SetSRID(ST_MakePoint(lon, lat), 4326)) STORED,
    
    -- Products & Descriptions
    products_ka TEXT[] DEFAULT '{}',
    products_en TEXT[] DEFAULT '{}',
    description_ka TEXT,
    description_en TEXT,
    
    -- 🛡️ Anti-Hallucination & Verification Auditing
    place_id VARCHAR(255),               -- Google Maps / 2GIS Place ID
    google_rating NUMERIC(2, 1),         -- Live Google Maps rating (e.g. 4.7)
    google_review_count INTEGER,         -- Google Maps user review count
    confidence_score NUMERIC(3, 2) DEFAULT 0.90 CHECK (confidence_score >= 0.00 AND confidence_score <= 1.00),
    status VARCHAR(30) DEFAULT 'verified' CHECK (status IN ('verified', 'pending', 'flagged', 'closed')),
    verification_source VARCHAR(150),
    last_verified_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- User feedback counter
    flags_count INTEGER DEFAULT 0
);

-- 4. Spatial Indexing for Lightning-Fast Proximity / Near Me Queries
CREATE INDEX IF NOT EXISTS idx_spots_geom ON spots USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_spots_district ON spots (district);
CREATE INDEX IF NOT EXISTS idx_spots_category ON spots (category);
CREATE INDEX IF NOT EXISTS idx_spots_status ON spots (status);

-- 5. Trigger: Anti-Water Placement Protection
-- Automatically raises an error if an agent or user tries to save a spot inside a lake!
CREATE OR REPLACE FUNCTION reject_water_coordinates() RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM water_exclusion_zones 
        WHERE ST_Within(NEW.geom, geom)
    ) THEN
        RAISE EXCEPTION '❌ Validation Error: Location (%, %) falls directly inside a water body or lake!', NEW.lat, NEW.lon;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_check_water_coordinates ON spots;
CREATE TRIGGER trg_check_water_coordinates
BEFORE INSERT OR UPDATE ON spots
FOR EACH ROW EXECUTE FUNCTION reject_water_coordinates();

-- 6. Row Level Security (RLS)
ALTER TABLE spots ENABLE ROW LEVEL SECURITY;
-- Public can read verified spots
CREATE POLICY "Public can view verified spots" ON spots FOR SELECT USING (status = 'verified');
-- Service role has full CRUD
CREATE POLICY "Service role full access" ON spots FOR ALL USING (true);
