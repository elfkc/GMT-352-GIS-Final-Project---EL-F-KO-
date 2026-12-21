# 4. Database Realisation, Real-Life Data Integration, and SQL Queries

---

## 1. Database Setup and Schema Implementation

To turn my ER diagram into a working spatial database, I created a PostgreSQL database named `gmt352_coastal_tourism` in pgAdmin 4 and enabled the PostGIS extension (`CREATE EXTENSION postgis`). Then, I ran `sql/01_schema.sql` to create all six tables (`coastal_zone`, `protected_area`, `tourism_facility`, `monitoring_station`, `water_quality_log`, and `tourism_activity_log`).

While building the schema, I added primary keys, foreign keys, `CHECK` constraints, and `ST_IsValid(geom)` rules so that invalid geometries cannot enter the database. I also created `GiST` spatial indexes on all four geometry columns to make spatial joins and buffer queries faster. For bathing water safety, I made `exceeds_threshold` an automatically generated column based on the Turkish Bathing Water Quality Regulation (*E. coli* > 500 CFU/100 mL or *Intestinal enterococci* > 200 CFU/100 mL).

---

## 2. Real-Life Dataset Integration and Row Counts

To satisfy both the real-life dataset requirement and the minimum 200 rows per table rule, I combined real OpenStreetMap (OSM) datasets with structured synthetic records. I downloaded three real spatial layers along the İzmir – Muğla – Antalya corridor via Overpass API and Overpass Turbo:

- `data/osm_facilities_real.geojson`: 225 real coastal tourism facilities (hotels, marinas, beaches, and dive centers).
- `data/osm_coastal_zones_real.geojson`: 250 real named bays, capes, and beaches used to build the coastal management zones.
- `data/osm_protected_areas_real.geojson`: Real protected areas, national parks, and nature reserves combined with official Special Environmental Protection Area (ÖÇKB) seeds.

Then, I ran `scripts/02_populate_database.py` to load these real datasets into PostgreSQL, add synthetic top-up records where needed, compute metric polygon areas dynamically in UTM (`EPSG:32635` west of 30°E and `EPSG:32636` east of 30°E), and update each coastal zone's PSR status (`Normal`, `Warning`, or `Restricted`).

| Table Name | Total Rows | Real Rows | Synthetic Rows |
| :--- | :---: | :---: | :---: |
| `coastal_zone` | 250 | 250 | 0 |
| `protected_area` | 205 | 111 | 94 |
| `tourism_facility` | 270 | 225 | 45 |
| `monitoring_station` | 220 | 0 | 220 |
| `water_quality_log` | 450 | 0 | 450 |
| `tourism_activity_log` | 450 | 0 | 450 |

In total, the database contains 1,845 records, including 586 real spatial features from OpenStreetMap and official coastal areas. Every row carries a `data_source` label (`real` or `synthetic`) to keep the model transparent.

---

## 3. Sample SQL Queries and Initial Insights

I wrote six spatial and analytical SQL queries in `sql/02_queries.sql` to test my design against the stakeholder use-cases, UN SDG indicators, and the Leka et al. (2022) PSR framework.

### Query 1: Provincial Carrying Capacity and PSR Status Summary (SDG 12.b.1)
- **Target Stakeholder:** Coastal and Municipal Planners
- **What It Does:** Groups coastal zones by province and counts `Normal`, `Warning`, and `Restricted` zones alongside average capacity usage and total estimated solid waste.
- **Key Findings:** Muğla has the largest number of monitored coastal zones (179 zones, with 88 marked as `Restricted` and an average capacity ratio of 0.804), generating 772.82 tons of estimated seasonal waste. İzmir follows with 41 zones (18 `Restricted`, 172.27 tons of waste), and Antalya has 30 zones (12 `Restricted`, 125.06 tons of waste). This shows planners where regional pressure is highest.

### Query 2: 500 m Protected Area Buffer Proximity Check (SDG 14.5.1)
- **Target Stakeholder:** Coastal Planners and Environmental Protection Specialists
- **What It Does:** Uses `ST_DWithin` and `ST_Distance` with dynamic metric UTM transformation (`EPSG:32635` / `EPSG:32636`) to find tourism facilities located inside or within 500 meters of a protected area.
- **Key Findings:** The query identified multiple real OpenStreetMap hotels, marinas, and beaches sitting directly inside (0.0 m) or very close to sensitive zones such as Karaburun–Ildır Bay ÖÇKB, Foça ÖÇKB, and coastal national parks (for example, distances of 44.5 m, 78.2 m, 101.2 m, and 153.3 m). This proves that the database can catch coastal setback and buffer risks accurately in meters.

### Query 3: Bathing Water Pollution Hotspots and Marine Traffic (SDG 14.1.1)
- **Target Stakeholder:** Environmental Protection Specialists
- **What It Does:** Joins monitoring stations, water quality logs, daily boat logs, and nearby facilities using `COUNT(DISTINCT wql.measurement_id)` to detect zones that exceed national *E. coli* or *Intestinal enterococci* limits.
- **Key Findings:** The top hotspot zones recorded up to 2 microbiological threshold violations during the summer season, with peak *E. coli* values reaching 1,361 to 1,386 CFU/100 mL (for example, Şat Burnu in İzmir with 79.0 average daily boats and Bozan Burnu in Muğla). Linking water anomalies with daily boat traffic helps specialists decide where to inspect wastewater and marine anchoring first.

### Query 4: Sustainable Tourism Jobs and Revenue vs. PSR Zone Status (SDG 8.9.1 & 8.9.2)
- **Target Stakeholder:** Coastal Planners and Local Tourism Operators
- **What It Does:** Compares total local employment, seasonal revenue, and Blue Flag certified facilities across `Normal`, `Warning`, and `Restricted` zones.
- **Key Findings:** A major sustainability insight appeared here: `Restricted` zones (118 zones, 162 facilities, 72 Blue Flag) generate 14,176 local jobs and 135.84 million USD in estimated seasonal revenue, which is more than double the `Normal` zones (64 zones, 6,328 jobs, 68.44 million USD). This shows that high economic value is currently concentrated in environmentally stressed zones, confirming why SDG 8.9 and SDG 14 must be planned together.

### Query 5: Recommended Clean, Uncrowded, Blue Flag Coastal Zones (SDG 8.9 & 14.1)
- **Target Stakeholder:** Tourists and Local Citizens
- **What It Does:** Uses a `NOT EXISTS` water-violation check to recommend `Normal` status zones that have at least one Blue Flag facility and low crowding (average capacity ratio <= 0.75).
- **Key Findings:** The system returned 12 clean and uncrowded alternatives across all three provinces, led by Poruklu Koyu, Green Pine Beach, and Plaj - Beach in Muğla (4 Blue Flag facilities each, capacity ratios between 0.397 and 0.486), TAYU Beach of Palms in İzmir (ratio 0.379), and Kekova Körfezi in Antalya (ratio 0.671). This directly helps shift tourist demand away from overloaded beaches.

### Query 6: Policy Response Sensitivity Analysis (Leka et al., 2022 Scenarios)
- **Target Stakeholder:** Coastal and Municipal Planners
- **What It Does:** Tests Leka et al. (2022)'s Scenario I (looser threshold: capacity ratio > 1.00) against Scenario II (stricter threshold: capacity ratio > 0.90) using a SQL `WITH` clause.
- **Key Findings:** Moving to a stricter carrying capacity policy increases the number of `Restricted` zones by 40 across the coastline: Muğla rises from 88 to 115 (+27 zones), İzmir rises from 18 to 27 (+9 zones), and Antalya rises from 12 to 16 (+4 zones). This shows how sensitive the coastline is to small policy changes.

---

## 4. Critical Evaluation and Real-World Data Limitations

While building and testing the database, I noticed three practical limitations that are important for a Geomatics Engineering evaluation:

1. **Rectangular Bounding-Box Spillover in Open Data:** Because I extracted OpenStreetMap bays and protected areas using rectangular geographic bounding boxes along the Aegean Sea, a few nearby Greek island locations (such as Kalymnos and Kos bays with Greek names) also entered the raw dataset. In a full production system, this would be solved by clipping open OSM downloads against an official national maritime boundary polygon before loading.
2. **Spatial Coverage Bias in OSM:** OpenStreetMap contains far more mapped coastal bays and facilities in Muğla (179 zones) than in Antalya (30 zones) within the queried tags. This confirms the ethical risk of open-data spatial bias that I noted in Document 2.
3. **Lack of Open Daily Visitor and Water APIs:** While static facility locations are easy to get from OSM, official daily beach visitor counts and live microbiological measurements are not published as open downloadable APIs in Türkiye. Combining open spatial layers with structured synthetic logs allowed me to validate the full PostGIS architecture, and the schema is ready to accept live institutional feeds whenever they become available.