-- ============================================================
-- GMT 352 GIS Final Project - Spatial Database Schema
-- Study Area: Izmir - Mugla - Antalya Coastline, Turkiye
-- ============================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- Clean reset if re-running the script
DROP TABLE IF EXISTS tourism_activity_log CASCADE;
DROP TABLE IF EXISTS water_quality_log CASCADE;
DROP TABLE IF EXISTS monitoring_station CASCADE;
DROP TABLE IF EXISTS tourism_facility CASCADE;
DROP TABLE IF EXISTS protected_area CASCADE;
DROP TABLE IF EXISTS coastal_zone CASCADE;

-- 1. COASTAL MANAGEMENT ZONES
CREATE TABLE coastal_zone (
    zone_id       SERIAL PRIMARY KEY,
    zone_name     VARCHAR(120) NOT NULL,
    province      VARCHAR(30) NOT NULL CHECK (province IN ('İzmir', 'Muğla', 'Antalya')),
    geom          GEOMETRY(MultiPolygon, 4326) NOT NULL CHECK (ST_IsValid(geom)),
    area_km2      NUMERIC(10, 3) CHECK (area_km2 > 0),
    coastline_km  NUMERIC(10, 3) CHECK (coastline_km > 0),
    pcc_daily     INTEGER NOT NULL CHECK (pcc_daily > 0),
    rcc_daily     INTEGER NOT NULL CHECK (rcc_daily > 0 AND rcc_daily <= pcc_daily),
    status_flag   VARCHAR(20) NOT NULL DEFAULT 'Normal'
                  CHECK (status_flag IN ('Normal', 'Warning', 'Restricted')),
    data_source   VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- 2. PROTECTED MARINE AND COASTAL AREAS
CREATE TABLE protected_area (
    mpa_id            SERIAL PRIMARY KEY,
    mpa_name          VARCHAR(150) NOT NULL,
    designation_type  VARCHAR(40) NOT NULL
                      CHECK (designation_type IN ('OCKB', 'MPA', 'National Park')),
    geom              GEOMETRY(MultiPolygon, 4326) NOT NULL CHECK (ST_IsValid(geom)),
    area_km2          NUMERIC(10, 3) CHECK (area_km2 > 0),
    buffer_limit_m    INTEGER NOT NULL DEFAULT 500 CHECK (buffer_limit_m > 0),
    data_source       VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- 3. TOURISM FACILITIES
CREATE TABLE tourism_facility (
    facility_id             SERIAL PRIMARY KEY,
    zone_id                 INTEGER NOT NULL REFERENCES coastal_zone(zone_id) ON DELETE CASCADE,
    facility_name           VARCHAR(150) NOT NULL,
    facility_type           VARCHAR(30) NOT NULL
                            CHECK (facility_type IN ('hotel', 'marina', 'beach', 'dive_center')),
    geom                    GEOMETRY(Point, 4326) NOT NULL CHECK (ST_IsValid(geom)),
    capacity_beds_or_berths INTEGER NOT NULL CHECK (capacity_beds_or_berths >= 0),
    is_blue_flag            BOOLEAN NOT NULL DEFAULT FALSE,
    local_employees         INTEGER NOT NULL CHECK (local_employees >= 0),
    seasonal_revenue_usd    NUMERIC(12, 2) NOT NULL CHECK (seasonal_revenue_usd >= 0),
    data_source             VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- 4. WATER QUALITY MONITORING STATIONS
CREATE TABLE monitoring_station (
    station_id     SERIAL PRIMARY KEY,
    zone_id        INTEGER NOT NULL REFERENCES coastal_zone(zone_id) ON DELETE CASCADE,
    station_code   VARCHAR(40) NOT NULL UNIQUE,
    agency_source  VARCHAR(100) NOT NULL,
    geom           GEOMETRY(Point, 4326) NOT NULL CHECK (ST_IsValid(geom)),
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,
    data_source    VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- 5. WATER QUALITY MEASUREMENTS
CREATE TABLE water_quality_log (
    measurement_id     SERIAL PRIMARY KEY,
    station_id         INTEGER NOT NULL REFERENCES monitoring_station(station_id) ON DELETE CASCADE,
    measurement_date   DATE NOT NULL,
    chlorophyll_a_ug_l NUMERIC(6, 2) NOT NULL CHECK (chlorophyll_a_ug_l >= 0),
    turbidity_ntu      NUMERIC(6, 2) NOT NULL CHECK (turbidity_ntu >= 0),
    e_coli_cfu         INTEGER NOT NULL CHECK (e_coli_cfu >= 0),
    enterococci_cfu    INTEGER NOT NULL CHECK (enterococci_cfu >= 0),
    exceeds_threshold  BOOLEAN GENERATED ALWAYS AS (
                           e_coli_cfu > 500 OR enterococci_cfu > 200
                       ) STORED,
    data_source        VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- 6. AGGREGATED TOURISM ACTIVITY LOGS
CREATE TABLE tourism_activity_log (
    log_id              SERIAL PRIMARY KEY,
    zone_id             INTEGER NOT NULL REFERENCES coastal_zone(zone_id) ON DELETE CASCADE,
    log_date            DATE NOT NULL,
    visitor_count       INTEGER NOT NULL CHECK (visitor_count >= 0),
    boat_count          INTEGER NOT NULL CHECK (boat_count >= 0),
    estimated_waste_ton NUMERIC(8, 3) NOT NULL CHECK (estimated_waste_ton >= 0),
    capacity_ratio      NUMERIC(6, 3) CHECK (capacity_ratio >= 0),
    data_source         VARCHAR(15) NOT NULL CHECK (data_source IN ('real', 'synthetic'))
);

-- ============================================================
-- SPATIAL (GiST) AND RELATIONAL INDEXES (NFR-03)
-- ============================================================
CREATE INDEX idx_coastal_zone_geom       ON coastal_zone USING GIST (geom);
CREATE INDEX idx_protected_area_geom     ON protected_area USING GIST (geom);
CREATE INDEX idx_tourism_facility_geom   ON tourism_facility USING GIST (geom);
CREATE INDEX idx_monitoring_station_geom ON monitoring_station USING GIST (geom);

CREATE INDEX idx_facility_zone_id        ON tourism_facility (zone_id);
CREATE INDEX idx_station_zone_id         ON monitoring_station (zone_id);
CREATE INDEX idx_water_log_station_date  ON water_quality_log (station_id, measurement_date);
CREATE INDEX idx_activity_log_zone_date  ON tourism_activity_log (zone_id, log_date);