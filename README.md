# Sustainable Coastal Tourism Carrying Capacity GIS (İzmir – Muğla – Antalya)

**Course:** GMT 352 – Geographic Information Systems (Final Project)  
**Department:** Department of Geomatics Engineering, Hacettepe University  
**Author:** Elif Koç  

---

## 1. Problem Statement and Project Overview

Summer tourism along the İzmir – Muğla – Antalya coastline brings high seasonal income and local employment, but it also puts heavy pressure on beaches, bathing water quality, and Marine Protected Areas (ÖÇKB / MPA). Today, tourism capacity data, water quality measurements, and protected area boundaries are usually managed separately, which makes it hard for local planners to balance economic growth with marine protection.

To solve this problem, I designed and built a PostgreSQL/PostGIS spatial database based on the Pressure–State–Response (PSR) carrying capacity framework of Leka et al. (2022). The system directly supports three UN Sustainable Development Goals:

- **SDG 14 (Life Below Water):** Detecting bathing water pollution (`14.1.1`) and checking 500 m buffer proximity around protected marine areas (`14.5.1`).
- **SDG 8 (Decent Work and Economic Growth):** Tracking local tourism employment (`8.9.2`) and seasonal revenue (`8.9.1`) alongside environmental limits.
- **SDG 12 (Responsible Consumption and Production):** Offering a repeatable spatial monitoring tool (`12.b.1`) to test looser and stricter management policies.

---

## 2. What Was Queried and Key Results (Q1–Q6)

I developed and validated six spatial and analytical SQL queries (`sql/02_queries.sql`) in pgAdmin 4 to answer real stakeholder questions. Below is a summary of what each query tested and what the database revealed:

| Query | Stakeholder & Goal | Key Findings from PostGIS |
| :--- | :--- | :--- |
| **Q1** | Planners: Provincial PSR status and waste overview (`SDG 12.b.1`) | Muğla has the highest coastal pressure (179 zones, 88 Restricted, 772.82 tons of seasonal waste, avg capacity ratio 0.804), followed by İzmir (41 zones, 18 Restricted, 172.27 tons) and Antalya (30 zones, 12 Restricted, 125.06 tons). |
| **Q2** | Planners & Environmental Specialists: 500 m protected area buffer check (`SDG 14.5.1`) | Dynamic metric UTM checks (`ST_DWithin`, `ST_Distance`) found real OpenStreetMap hotels, marinas, and beaches sitting inside (0.0 m) or within 500 m (for example, 44.5 m to 223.4 m) of Karaburun–Ildır Bay ÖÇKB, Foça ÖÇKB, and coastal national parks. |
| **Q3** | Environmental Specialists: Water pollution hotspots and boat traffic (`SDG 14.1.1`) | Hotspot zones recorded up to 2 microbiological threshold violations (*E. coli* > 500 or *Enterococci* > 200), with peak *E. coli* reaching 1,361–1,386 CFU/100 mL and high daily boat traffic (for example, Şat Burnu with 79.0 avg daily boats). |
| **Q4** | Planners & Operators: Jobs and revenue vs. PSR status (`SDG 8.9.1 & 8.9.2`) | Restricted zones (118 zones, 162 facilities, 72 Blue Flag) generate 14,176 local jobs and 135.84 million USD in seasonal revenue—more than double the Normal zones (64 zones, 6,328 jobs, 68.44 million USD). |
| **Q5** | Tourists & Citizens: Clean, uncrowded Blue Flag alternatives (`SDG 8.9 & 14.1`) | The system recommended 12 clean, Normal-status zones with zero water violations and low crowding (avg ratio <= 0.75), including Poruklu Koyu, Green Pine Beach, TAYU Beach of Palms, and Kekova Körfezi. |
| **Q6** | Planners: Policy sensitivity test (Leka et al., 2022 Scenarios I vs. II) | Switching from a looser capacity threshold (> 1.00) to a stricter threshold (> 0.90) adds 40 newly Restricted zones across the coastline (+27 in Muğla, +9 in İzmir, and +4 in Antalya). |

### Main Takeaway
The query results show a clear sustainability conflict: most tourism jobs and seasonal revenue are currently concentrated in environmentally stressed (`Restricted`) zones, and even a small tightening of carrying capacity rules shifts 40 additional bays into `Restricted` status. At the same time, the database proves that clean, uncrowded Blue Flag alternatives exist and can be used to redistribute visitor demand safely.

---

## 3. Database Summary

The PostGIS database (`gmt352_coastal_tourism`) contains 1,845 records across six tables, including 586 real spatial features downloaded from OpenStreetMap (Overpass API / Overpass Turbo) and official protected area references. Every record is labeled as `real` or `synthetic` for full transparency:

| Table Name | Total Rows | Real Rows | Synthetic Rows |
| :--- | :---: | :---: | :---: |
| `coastal_zone` | 250 | 250 | 0 |
| `protected_area` | 205 | 111 | 94 |
| `tourism_facility` | 270 | 225 | 45 |
| `monitoring_station` | 220 | 0 | 220 |
| `water_quality_log` | 450 | 0 | 450 |
| `tourism_activity_log` | 450 | 0 | 450 |

---

## 4. Repository Structure

```text
├── data/
│   ├── osm_coastal_zones_real.geojson       # 250 real OSM bays, capes, and beaches
│   ├── osm_facilities_real.geojson          # 225 real OSM hotels, marinas, beaches, dive centers
│   └── osm_protected_areas_real.geojson     # Real OSM protected areas & national parks
├── diagrams/                                # Exported ER and UML diagrams (PNG)
├── docs/
│   ├── 01_problem_sdg_and_literature.md     # Problem definition, SDGs, and Leka et al. (2022)
│   ├── 02_legal_and_ethical_aspects.md      # Turkish coastal/water/KVKK laws and ethics
│   ├── 03_system_design_and_diagrams.md     # Mini-world, stakeholders, FR/NFR, ER & UML
│   └── 04_database_and_queries.md           # Database implementation and Q1–Q6 insights
├── maps/                                    # QGIS thematic maps (PNG)
├── report/                                  # Final report and query output screenshots
├── scripts/
│   ├── 01_fetch_real_osm_data.py            # Overpass API fetcher for real OSM layers
│   └── 02_populate_database.py              # PostgreSQL/PostGIS loader & UTM/PSR updater
└── sql/
    ├── 01_schema.sql                        # 6-table PostGIS schema, constraints, GiST indexes
    └── 02_queries.sql                       # 6 spatial and analytical stakeholder queries
```

---

## 5. Tech Stack, Standards, and How to Reproduce

- **Database & GIS:** PostgreSQL with PostGIS (pgAdmin 4), Python 3 (`requests`, `psycopg2-binary`), and QGIS.
- **Coordinate Reference Systems:** Stored in `EPSG:4326` (WGS 84) and dynamically transformed to metric UTM zones (`EPSG:32635` west of 30°E and `EPSG:32636` east of 30°E) for area and 500 m buffer calculations.
- **Privacy (KVKK Law No. 6698):** All visitor and boat counts are stored only as anonymized daily zone totals.

To reproduce the database locally:
1. Create a PostgreSQL database named `gmt352_coastal_tourism` and enable PostGIS.
2. Run `sql/01_schema.sql` in pgAdmin 4 to create the six tables, constraints, and `GiST` spatial indexes.
3. Install Python dependencies and load the real OpenStreetMap GeoJSON files with synthetic top-up logs:
   ```bash
   pip install requests psycopg2-binary
   python scripts/02_populate_database.py
   ```
4. Run the six analytical and spatial queries in `sql/02_queries.sql` inside pgAdmin 4.

---

## 6. Data Attribution and Licenses

- **OpenStreetMap:** © OpenStreetMap contributors (ODbL).
- **Protected Areas Reference:** Protected Planet (WDPA – UNEP-WCMC & IUCN) and OpenStreetMap.
- **Reference Standards:** Turkish Coastal Law No. 3621, Environmental Law No. 2872, Bathing Water Quality Regulation, KVKK Law No. 6698, and TÜRÇEV Blue Flag criteria.