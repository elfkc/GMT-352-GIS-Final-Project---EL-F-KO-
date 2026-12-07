# Requirements Ready – I: Mini-World, Stakeholders, Data Sources, and Initial Requirements
---

## 1. Mini-World Definition

The mini-world of this project represents the coastal and marine tourism system along the İzmir – Muğla – Antalya coastline in Türkiye (including popular tourist hubs and sensitive zones such as Çeşme, Kuşadası, Bodrum, Gökova, Fethiye–Göcek, Kaş–Kekova, Kemer, and Alanya).

Inside this mini-world, five main spatial and operational elements interact with each other:
- **Coastal Management Zones:** Beaches, bays, and shoreline segments where tourist crowding and carrying capacity are monitored.
- **Protected Marine and Coastal Areas:** Official Special Environmental Protection Areas (ÖÇKB), Marine Protected Areas (MPA), and sensitive seabed habitats.
- **Tourism Facilities:** Coastal hotels, eco-certified resorts, marinas, dive centers, and Blue Flag beaches that generate local jobs and income.
- **Water Quality Monitoring Stations and Measurements:** Locations where sea water parameters are recorded over time.
- **Aggregated Tourism Activity Logs:** Daily or seasonal visitor and boat counts, estimated local income, and waste load per coastal zone.

---

## 2. Stakeholders and How the System Will Serve Them

1. **Coastal / Municipal Planners**
   - *Who they are:* Local and regional authorities managing shoreline zoning, marinas, and tourism capacity.
   - *How my system will serve them:* They can find overcrowded coastal zones and check if planned facilities are too close to protected marine areas. They can also compare tourism income (SDG 8.9) with environmental limits (SDG 14).

2. **Environmental Protection Specialists**
   - *Who they are:* Biologists and environmental officers monitoring ÖÇKB/MPA zones and coastal water quality.
   - *How my system will serve them:* They can track water pollution warnings (*E. coli*, *Intestinal enterococci*, chlorophyll-a, and turbidity). They can also see which marinas or crowded bays are near these anomalies and need protection alerts.

3. **Local Tourism Operators and Cooperatives**
   - *Who they are:* Eco-hotels, local boat tour cooperatives, dive centers, and Blue Flag beach managers.
   - *How my system will serve them:* They can view permitted and restricted coastal zones, check eco-certification status (such as Blue Flag), and show their contribution to local employment.

4. **Tourists and Local Citizens**
   - *Who they are:* Domestic and international visitors choosing beaches and coastal activities.
   - *How my system will serve them:* They can search for clean, less crowded, and eco-certified (Blue Flag) coastal areas instead of visiting already overloaded beaches.

5. **GIS / Database Administrator**
   - *Who they are:* The geomatics engineer managing the spatial database (myself in this project).
   - *How my system will serve them:* I will use the system to import open datasets, standardize coordinate reference systems, apply KVKK privacy rules, and validate spatial queries.

---

## 3. Planned Open-Source Datasets

In Weeks 2 and 3, I plan to use the following free open-source datasets:

- **OpenStreetMap (OSM) via Overpass API / Geofabrik:** Locations of hotels, marinas, beaches, and dive spots across İzmir, Muğla, and Antalya.
- **Protected Planet (WDPA):** Vector polygon boundaries of Marine Protected Areas and ÖÇKB zones.
- **Copernicus Marine Service (CMEMS) / Coastal Hub:** Satellite marine indicators such as chlorophyll-a, turbidity, and sea surface temperature.
- **EMODnet (Human Activities & Seabed Habitats):** Coastal habitat and maritime activity reference layers.
- **TÜRÇEV Blue Flag & National Bathing Water Information:** Blue Flag beach/marina locations and national bathing water quality benchmarks.

To reach at least 200 records per database table, I will combine these real open-source datasets with structured synthetic records.

---

## 4. Initial System Requirements

### 4.1 Functional Requirements
- **01:** The system shall store coastal zone polygons along with Physical and Real Carrying Capacity (`PCC` / `RCC`) values.
- **02:** The system shall store tourism facility locations, facility types, eco-certification status (e.g., Blue Flag), local employee counts, and estimated seasonal income.
- **03:** The system shall store Marine Protected Area (`MPA` / ÖÇKB) boundaries and check spatial intersections or buffer distances (e.g., 500 m) with tourism facilities.
- **04:** The system shall record time-stamped water quality measurements linked to spatial monitoring stations and flag values that exceed official thresholds.
- **05:** The system shall store aggregated daily or seasonal visitor and boat counts per coastal zone and calculate capacity usage percentages.
- **06:** The system shall classify coastal zones into clear sustainability statuses (`Normal`, `Warning`, or `Restricted`) based on crowding and water quality rules.
- **07:** The system shall support at least five spatial and analytical SQL queries for stakeholder use-cases and UN SDG indicator evaluation (`14.1.1`, `14.5.1`, `8.9.1`, `8.9.2`, `12.b.1`).
- **08:** The system shall store a data source label (`real` or `synthetic`) for every record so simulated values are clearly separated from real measurements.

### 4.2 Non-Functional and Geomatics Requirements
- **1-Coordinate Reference Systems:** Geometries will be stored in `EPSG:4326` (WGS 84) and projected to metric UTM coordinates (`EPSG:32635` / `EPSG:32636`) before calculating areas, lengths, or buffer distances.
- **2-Database Volume:** Every table in the final PostGIS database must contain **at least 200 rows**, combining real open-source data with labeled synthetic records.
- **3-Spatial Indexing:** Spatial columns will use `GiST` indexes so spatial queries run efficiently.
- **4-Privacy Compliance:** In line with KVKK (Law No. 6698), no personal tourist data will be stored; all visitor counts must remain aggregated.
- **5-Data Integrity:** Primary keys, foreign keys, domain checks, and valid geometry rules (`ST_IsValid`) will be enforced.
- **6-Version Control & Licensing:** All project files will be tracked on GitHub, and all open datasets will include proper source attribution.