-- =====================================================================
-- GMT 352 GIS Final Project - Spatial and Analytical SQL Queries
-- =====================================================================


-- =====================================================================
-- QUERY 1: Provincial Carrying Capacity & PSR Status Summary
-- Stakeholder: Coastal and Municipal Planners
-- SDG Link: SDG 12.b.1 (Sustainable tourism monitoring tool)
-- Purpose: Compare how many coastal zones are Normal, Warning, or
--          Restricted in Izmir, Mugla, and Antalya, along with average
--          capacity usage and total estimated solid waste.
-- =====================================================================
SELECT
    cz.province,
    COUNT(DISTINCT cz.zone_id) AS total_zones,
    COUNT(DISTINCT cz.zone_id) FILTER (WHERE cz.status_flag = 'Normal') AS normal_zones,
    COUNT(DISTINCT cz.zone_id) FILTER (WHERE cz.status_flag = 'Warning') AS warning_zones,
    COUNT(DISTINCT cz.zone_id) FILTER (WHERE cz.status_flag = 'Restricted') AS restricted_zones,
    ROUND(AVG(tal.capacity_ratio), 3) AS avg_capacity_ratio,
    ROUND(SUM(tal.estimated_waste_ton), 2) AS total_waste_ton
FROM coastal_zone cz
LEFT JOIN tourism_activity_log tal ON tal.zone_id = cz.zone_id
GROUP BY cz.province
ORDER BY restricted_zones DESC;


-- =====================================================================
-- QUERY 2: 500 m Protected Area Buffer Proximity Check (Dynamic UTM)
-- Stakeholder: Coastal Planners & Environmental Protection Specialists
-- SDG Link: SDG 14.5.1 (Protection of marine and coastal areas)
-- Purpose: Find tourism facilities located inside or within 500 meters
--          of a protected area using dynamic metric UTM transformation
--          (EPSG:32635 west of 30E, EPSG:32636 east of 30E).
-- =====================================================================
SELECT
    tf.facility_name,
    tf.facility_type,
    tf.data_source AS facility_source,
    cz.province,
    pa.mpa_name,
    pa.designation_type,
    ROUND(
        ST_Distance(
            ST_Transform(tf.geom, CASE WHEN ST_X(tf.geom) < 30 THEN 32635 ELSE 32636 END),
            ST_Transform(pa.geom, CASE WHEN ST_X(tf.geom) < 30 THEN 32635 ELSE 32636 END)
        )::numeric,
        1
    ) AS distance_m
FROM tourism_facility tf
JOIN coastal_zone cz ON cz.zone_id = tf.zone_id
JOIN protected_area pa
  ON ST_DWithin(
      ST_Transform(tf.geom, CASE WHEN ST_X(tf.geom) < 30 THEN 32635 ELSE 32636 END),
      ST_Transform(pa.geom, CASE WHEN ST_X(tf.geom) < 30 THEN 32635 ELSE 32636 END),
      pa.buffer_limit_m
  )
ORDER BY distance_m ASC, tf.facility_name ASC
LIMIT 25;


-- =====================================================================
-- QUERY 3: Bathing Water Pollution Hotspots & Marine Traffic Pressure
-- Stakeholder: Environmental Protection Specialists
-- SDG Link: SDG 14.1.1 (Reducing coastal and marine pollution)
-- Purpose: Identify coastal zones with national microbiological water
--          violations (E. coli > 500 or Enterococci > 200) and link
--          them to average daily boat traffic and facility density.
-- =====================================================================
SELECT
    cz.zone_name,
    cz.province,
    COUNT(DISTINCT wql.measurement_id) FILTER (WHERE wql.exceeds_threshold) AS violation_count,
    MAX(wql.e_coli_cfu) AS max_e_coli,
    MAX(wql.enterococci_cfu) AS max_enterococci,
    ROUND(AVG(wql.chlorophyll_a_ug_l), 2) AS avg_chlorophyll_a,
    ROUND(AVG(tal.boat_count), 1) AS avg_daily_boats,
    COUNT(DISTINCT tf.facility_id) AS nearby_facilities
FROM coastal_zone cz
JOIN monitoring_station ms ON ms.zone_id = cz.zone_id
JOIN water_quality_log wql ON wql.station_id = ms.station_id
LEFT JOIN tourism_activity_log tal ON tal.zone_id = cz.zone_id
LEFT JOIN tourism_facility tf ON tf.zone_id = cz.zone_id
GROUP BY cz.zone_id, cz.zone_name, cz.province
HAVING COUNT(wql.measurement_id) FILTER (WHERE wql.exceeds_threshold) > 0
ORDER BY violation_count DESC, max_e_coli DESC
LIMIT 20;


-- =====================================================================
-- QUERY 4: Sustainable Tourism Jobs & Revenue vs. PSR Zone Status
-- Stakeholder: Coastal Planners & Local Tourism Operators
-- SDG Link: SDG 8.9.1 & 8.9.2 (Tourism economy and local employment)
-- Purpose: Compare total local employees, estimated seasonal revenue,
--          and Blue Flag certified facilities across Normal, Warning,
--          and Restricted coastal zones.
-- =====================================================================
SELECT
    cz.status_flag AS psr_status,
    COUNT(DISTINCT cz.zone_id) AS zone_count,
    COUNT(tf.facility_id) AS total_facilities,
    COUNT(tf.facility_id) FILTER (WHERE tf.is_blue_flag) AS blue_flag_facilities,
    COALESCE(SUM(tf.local_employees), 0) AS total_local_employees,
    ROUND(COALESCE(SUM(tf.seasonal_revenue_usd), 0) / 1000000.0, 2) AS total_revenue_million_usd
FROM coastal_zone cz
LEFT JOIN tourism_facility tf ON tf.zone_id = cz.zone_id
GROUP BY cz.status_flag
ORDER BY total_local_employees DESC;


-- =====================================================================
-- QUERY 5: Recommended Clean, Uncrowded, Blue Flag Coastal Zones
-- Stakeholder: Tourists and Local Citizens
-- SDG Link: SDG 8.9 & SDG 14.1 (Guiding visitors to sustainable zones)
-- Purpose: Help visitors find Normal status coastal zones that have at
--          least one Blue Flag facility, low crowding (avg ratio <= 0.75),
--          and zero bathing water threshold violations.
-- =====================================================================
SELECT
    cz.zone_name,
    cz.province,
    cz.rcc_daily,
    COUNT(DISTINCT tf.facility_id) FILTER (WHERE tf.is_blue_flag) AS blue_flag_count,
    ROUND(COALESCE(AVG(tal.capacity_ratio), 0), 3) AS avg_capacity_ratio
FROM coastal_zone cz
JOIN tourism_facility tf ON tf.zone_id = cz.zone_id
LEFT JOIN tourism_activity_log tal ON tal.zone_id = cz.zone_id
WHERE cz.status_flag = 'Normal'
  AND NOT EXISTS (
      SELECT 1
      FROM monitoring_station ms
      JOIN water_quality_log wql ON wql.station_id = ms.station_id
      WHERE ms.zone_id = cz.zone_id
        AND wql.exceeds_threshold = TRUE
  )
GROUP BY cz.zone_id, cz.zone_name, cz.province, cz.rcc_daily
HAVING COUNT(DISTINCT tf.facility_id) FILTER (WHERE tf.is_blue_flag) >= 1
   AND COALESCE(AVG(tal.capacity_ratio), 0) <= 0.75
ORDER BY blue_flag_count DESC, avg_capacity_ratio ASC
LIMIT 15;


-- =====================================================================
-- QUERY 6: Policy Response Sensitivity (Leka et al. 2022 Scenarios)
-- Stakeholder: Coastal and Municipal Planners
-- Literature Link: Leka et al. (2022) Scenario I (Looser) vs.
--                  Scenario II (Stricter) coastal management response
-- Purpose: Test how many coastal zones shift to Restricted status if
--          planners adopt stricter carrying capacity limits
--          (Warning > 0.70, Restricted > 0.90) instead of standard limits.
-- =====================================================================
WITH zone_pressure AS (
    SELECT
        cz.zone_id,
        cz.province,
        COALESCE(MAX(tal.capacity_ratio), 0) AS peak_ratio,
        BOOL_OR(COALESCE(wql.exceeds_threshold, FALSE)) AS has_water_violation
    FROM coastal_zone cz
    LEFT JOIN tourism_activity_log tal ON tal.zone_id = cz.zone_id
    LEFT JOIN monitoring_station ms ON ms.zone_id = cz.zone_id
    LEFT JOIN water_quality_log wql ON wql.station_id = ms.station_id
    GROUP BY cz.zone_id, cz.province
)
SELECT
    province,
    COUNT(*) AS total_zones,
    COUNT(*) FILTER (WHERE peak_ratio > 1.00 OR has_water_violation) AS restricted_scenario_1_looser,
    COUNT(*) FILTER (WHERE peak_ratio > 0.90 OR has_water_violation) AS restricted_scenario_2_stricter,
    (
        COUNT(*) FILTER (WHERE peak_ratio > 0.90 OR has_water_violation)
        - COUNT(*) FILTER (WHERE peak_ratio > 1.00 OR has_water_violation)
    ) AS newly_restricted_zones
FROM zone_pressure
GROUP BY province
ORDER BY newly_restricted_zones DESC;