# 3. System Design, Requirements, and Diagrams

---

## 1. Mini-World Definition

The mini-world of my project represents the coastal and marine tourism system along the İzmir – Muğla – Antalya coastline in Türkiye. This region includes busy summer destinations and sensitive marine areas such as Çeşme, Kuşadası, Bodrum, Gökova, Fethiye–Göcek, Kaş–Kekova, Kemer, and Alanya.

When I thought about how to model this coastline in a spatial database, I decided to focus on six main elements that interact with each other:

1. **Coastal Management Zones (`coastal_zone`):** Shoreline segments, bays, and beaches where I track Physical Carrying Capacity (`pcc_daily`), Real Carrying Capacity (`rcc_daily`), and current sustainability status.
2. **Protected Marine and Coastal Areas (`protected_area`):** Official Special Environmental Protection Areas (ÖÇKB), Marine Protected Areas (MPA), and sensitive coastal habitats from WDPA.
3. **Tourism Facilities (`tourism_facility`):** Coastal hotels, marinas, beaches, and dive centers that create local jobs and seasonal income.
4. **Water Quality Monitoring Stations (`monitoring_station`):** Coastal sampling points and satellite reference locations along the shoreline.
5. **Water Quality Measurements (`water_quality_log`):** Time-stamped bathing water observations (*chlorophyll-a*, *turbidity*, *Escherichia coli*, and *Intestinal enterococci*).
6. **Aggregated Tourism Activity Logs (`tourism_activity_log`):** Anonymized daily visitor counts, boat counts, and estimated solid waste loads per coastal zone.

---

## 2. Stakeholders and How the System Serves Them

Before designing the tables, I identified five stakeholder groups who need this GIS system and defined how each group will use it:

1. **Coastal and Municipal Planners**
   - *Who they are:* Local and regional authorities responsible for shoreline zoning, marina permits, and tourism capacity planning.
   - *How my system serves them:* They can find overcrowded coastal zones, check whether tourism facilities are inside the 500 m protection buffer of Marine Protected Areas, and compare tourism income (SDG 8.9) with environmental limits (SDG 14).

2. **Environmental Protection Specialists**
   - *Who they are:* Marine biologists and environmental officers monitoring ÖÇKB/MPA zones and bathing water quality.
   - *How my system serves them:* They can detect water pollution alerts (*E. coli*, *Intestinal enterococci*, *chlorophyll-a*, and *turbidity*) and see which crowded bays or marinas are near those pollution points.

3. **Local Tourism Operators and Cooperatives**
   - *Who they are:* Eco-hotels, local boat tour cooperatives, dive centers, and Blue Flag beach managers.
   - *How my system serves them:* They can check active coastal zone statuses (`Normal`, `Warning`, or `Restricted`), verify their Blue Flag status, and show how many local jobs they create.

4. **Tourists and Local Citizens**
   - *Who they are:* Domestic and international visitors choosing beaches and marine activities.
   - *How my system serves them:* They can search for clean, less crowded, and Blue Flag certified coastal zones instead of visiting already overloaded beaches.

5. **GIS / Database Administrator**
   - *Who they are:* The geomatics engineer managing the spatial database (myself in this project).
   - *How my system serves them:* I use the system to import open-source datasets, standardize Coordinate Reference Systems, enforce KVKK aggregation rules, and test spatial SQL queries.

---

## 3. System Requirements

### 3.1 Functional Requirements (FR)

- **FR-01 (Coastal Zones and Carrying Capacity):** The system shall store coastal management zone polygons with their surface area (km2), coastline length (km), Physical Carrying Capacity (`pcc_daily`), and Real Carrying Capacity (`rcc_daily`).
- **FR-02 (Protected Area Spatial Checks):** The system shall store Marine Protected Area (MPA / ÖÇKB) polygons and support spatial intersection (`ST_Intersects`) and 500 m metric buffer checks (`ST_DWithin`) against tourism facilities.
- **FR-03 (Tourism Facilities and Socioeconomic Data):** The system shall store point locations of tourism facilities, facility types (`hotel`, `marina`, `beach`, `dive_center`), Blue Flag status, local employee counts, and estimated seasonal revenue.
- **FR-04 (Water Quality Thresholds):** The system shall store time-stamped water quality measurements linked to monitoring stations and flag records that exceed official national thresholds (*E. coli* > 500 CFU/100 mL or *Intestinal enterococci* > 200 CFU/100 mL).
- **FR-05 (Aggregated Tourism Activity):** The system shall store anonymized daily visitor and boat counts per coastal zone and calculate the carrying capacity usage ratio (`visitor_count / rcc_daily`).
- **FR-06 (PSR Status Classification):** Following the Pressure–State–Response (PSR) model from Leka et al. (2022), the system shall classify each coastal zone into three states: `Normal` (capacity ratio <= 0.80 and clean water), `Warning` (capacity ratio between 0.81 and 1.00, or near a sensitive protected area), and `Restricted` (capacity ratio > 1.00 or active microbiological water violation).
- **FR-07 (SDG and Stakeholder Queries):** The system shall support at least five spatial and analytical SQL queries linked to stakeholder use-cases and UN SDG indicators (`14.1.1`, `14.5.1`, `8.9.1`, `8.9.2`, and `12.b.1`).
- **FR-08 (Data Source Labeling):** Every record in every table shall include a `data_source` column (`real` or `synthetic`) to clearly separate real open-source data from simulated records.

### 3.2 Non-Functional and Geomatics Requirements (NFR)

- **NFR-01 (Coordinate Reference Systems):** All geometries shall be stored in `EPSG:4326` (WGS 84) and transformed dynamically into metric UTM projections (`EPSG:32635` for longitudes < 30°E and `EPSG:32636` for longitudes >= 30°E) before calculating areas, lengths, or buffer distances.
- **NFR-02 (Minimum Database Volume):** Every table in the realized PostGIS database shall contain at least 200 rows, combining real open-source datasets with structured synthetic records.
- **NFR-03 (Spatial Indexing):** All geometry columns shall use `GiST` spatial indexes so that spatial joins and buffer queries run efficiently.
- **NFR-04 (Privacy Compliance – KVKK):** Under Personal Data Protection Law No. 6698 (KVKK), no personal tourist or boat owner identifiers shall be stored; all visitor and boat counts must stay aggregated at the zone level.
- **NFR-05 (Data Integrity):** Primary keys, foreign keys, `CHECK` constraints, and geometry validity checks (`ST_IsValid`) shall be enforced in PostgreSQL/PostGIS.
- **NFR-06 (Version Control and Attribution):** All scripts, SQL files, and documentation shall be tracked on GitHub, and all open-source datasets shall include proper source attribution.

---

## 4. Entity–Relationship (ER) Diagram

I designed six core entities in my relational spatial database so that spatial layers (zones, protected areas, facilities, stations) are cleanly separated from time-series logs (water quality and daily tourism activity).

For `PROTECTED_AREA` and `COASTAL_ZONE`, I decided not to use a fixed foreign key. Because a Marine Protected Area polygon can overlap more than one coastal zone, it is much more accurate to evaluate their relationship dynamically in PostGIS using `ST_Intersects` and `ST_DWithin`.

```mermaid
erDiagram
    COASTAL_ZONE {
        int zone_id PK
        varchar zone_name
        varchar province
        geometry geom "Polygon (EPSG:4326)"
        numeric area_km2
        numeric coastline_km
        int pcc_daily
        int rcc_daily
        varchar status_flag "Normal | Warning | Restricted"
        varchar data_source "real | synthetic"
    }

    PROTECTED_AREA {
        int mpa_id PK
        varchar mpa_name
        varchar designation_type "OCKB | MPA | National Park"
        geometry geom "Polygon (EPSG:4326)"
        numeric area_km2
        int buffer_limit_m "Default 500"
        varchar data_source "real | synthetic"
    }

    TOURISM_FACILITY {
        int facility_id PK
        int zone_id FK
        varchar facility_name
        varchar facility_type "hotel | marina | beach | dive_center"
        geometry geom "Point (EPSG:4326)"
        int capacity_beds_or_berths
        boolean is_blue_flag
        int local_employees
        numeric seasonal_revenue_usd
        varchar data_source "real | synthetic"
    }

    MONITORING_STATION {
        int station_id PK
        int zone_id FK
        varchar station_code
        varchar agency_source
        geometry geom "Point (EPSG:4326)"
        boolean is_active
        varchar data_source "real | synthetic"
    }

    WATER_QUALITY_LOG {
        int measurement_id PK
        int station_id FK
        date measurement_date
        numeric chlorophyll_a_ug_l
        numeric turbidity_ntu
        int e_coli_cfu
        int enterococci_cfu
        boolean exceeds_threshold
        varchar data_source "real | synthetic"
    }

    TOURISM_ACTIVITY_LOG {
        int log_id PK
        int zone_id FK
        date log_date
        int visitor_count
        int boat_count
        numeric estimated_waste_ton
        numeric capacity_ratio
        varchar data_source "real | synthetic"
    }

    COASTAL_ZONE ||--o{ TOURISM_FACILITY : "contains (1:N)"
    COASTAL_ZONE ||--o{ MONITORING_STATION : "hosts (1:N)"
    COASTAL_ZONE ||--o{ TOURISM_ACTIVITY_LOG : "records daily (1:N)"
    MONITORING_STATION ||--o{ WATER_QUALITY_LOG : "measures (1:N)"
    COASTAL_ZONE }o--o{ PROTECTED_AREA : "spatially overlaps (M:N)"
```

### Key Relationships Summary

- **COASTAL_ZONE to TOURISM_FACILITY (1:N):** Each coastal zone can contain zero or more tourism facilities, and each facility belongs to one coastal management zone.
- **COASTAL_ZONE to MONITORING_STATION (1:N):** Each coastal zone hosts one or more water quality monitoring stations.
- **MONITORING_STATION to WATER_QUALITY_LOG (1:N):** Each monitoring station records multiple time-stamped water quality measurements over time.
- **COASTAL_ZONE to TOURISM_ACTIVITY_LOG (1:N):** Each coastal zone collects daily aggregated visitor and boat activity logs.
- **COASTAL_ZONE and PROTECTED_AREA (M:N Spatial Relationship):** Evaluated dynamically in PostGIS through `ST_Intersects` and `ST_DWithin` to detect boundary overlaps and 500 m buffer proximity.

---

## 5. Additional UML Design Diagrams

To support my ER schema and explain both the static structure and dynamic behavior of the system, I prepared three UML diagrams: a Use-Case Diagram, a Class Diagram, and a State-Machine Diagram.

### 5.1 Use-Case Diagram

This diagram shows the functional requirements of the system and how each of the five stakeholder groups interacts with the main use-cases.

```mermaid
flowchart LR
    Planner(["Coastal / Municipal Planner"])
    EnvSpec(["Environmental Specialist"])
    Operator(["Local Tourism Operator"])
    Tourist(["Tourist / Citizen"])
    Admin(["GIS / Database Admin"])

    subgraph System ["Sustainable Coastal Tourism GIS (PostGIS)"]
        UC1(("Evaluate Carrying Capacity & PSR Status"))
        UC2(("Check 500m Protected Area Buffer"))
        UC3(("Monitor Bathing Water Thresholds"))
        UC4(("Analyze Sustainable Jobs & Revenue - SDG 8.9"))
        UC5(("Find Clean & Blue Flag Beaches"))
        UC6(("Import Spatial Data & Transform CRS"))
        UC7(("Validate KVKK Aggregation & Geometry"))
    end

    Planner --> UC1
    Planner --> UC2
    Planner --> UC4

    EnvSpec --> UC3
    EnvSpec --> UC2

    Operator --> UC1
    Operator --> UC4

    Tourist --> UC5

    Admin --> UC6
    Admin --> UC7

    UC1 -. "<<include>>" .-> UC3
    UC6 -. "<<include>>" .-> UC7
    UC5 -. "<<extend>>" .-> UC1
```

### 5.2 Class Diagram

This diagram models the system classes, their private attributes (`-`), public operations (`+`), and static relationships (composition and spatial association).

```mermaid
classDiagram
    class CoastalZone {
        -int zone_id
        -string zone_name
        -string province
        -Polygon geom
        -float area_km2
        -float coastline_km
        -int pcc_daily
        -int rcc_daily
        -string status_flag
        -string data_source
        +calculateAreaMetric() float
        +evaluatePSRStatus() string
    }

    class ProtectedArea {
        -int mpa_id
        -string mpa_name
        -string designation_type
        -Polygon geom
        -float area_km2
        -int buffer_limit_m
        -string data_source
        +checkBufferViolation(Point) bool
    }

    class TourismFacility {
        -int facility_id
        -string facility_name
        -string facility_type
        -Point geom
        -int capacity_beds_or_berths
        -bool is_blue_flag
        -int local_employees
        -float seasonal_revenue_usd
        -string data_source
        +getSocioeconomicScore() float
    }

    class MonitoringStation {
        -int station_id
        -string station_code
        -string agency_source
        -Point geom
        -bool is_active
        -string data_source
        +getLatestMeasurement() WaterQualityLog
    }

    class WaterQualityLog {
        -int measurement_id
        -date measurement_date
        -float chlorophyll_a_ug_l
        -float turbidity_ntu
        -int e_coli_cfu
        -int enterococci_cfu
        -bool exceeds_threshold
        -string data_source
        +checkNationalLimits() bool
    }

    class TourismActivityLog {
        -int log_id
        -date log_date
        -int visitor_count
        -int boat_count
        -float estimated_waste_ton
        -float capacity_ratio
        -string data_source
        +computeCapacityRatio(int rcc) float
    }

    CoastalZone "1" *-- "0..*" TourismFacility : contains
    CoastalZone "1" *-- "1..*" MonitoringStation : hosts
    CoastalZone "1" *-- "0..*" TourismActivityLog : records
    MonitoringStation "1" *-- "1..*" WaterQualityLog : logs
    CoastalZone "0..*" -- "0..*" ProtectedArea : intersects / buffers
```

### 5.3 State-Machine Diagram

Following the Pressure–State–Response (PSR) logic of Leka et al. (2022), this diagram shows the lifecycle of a `CoastalZone` and the conditions that cause transitions between `Normal`, `Warning`, and `Restricted` states.

```mermaid
stateDiagram-v2
    [*] --> Normal : Zone initialized (ratio <= 0.80 & clean water)

    Normal --> Warning : Capacity ratio 0.81 - 1.00 OR near MPA buffer
    Warning --> Normal : Seasonal pressure drops (ratio <= 0.80)

    Warning --> Restricted : Capacity ratio > 1.00 OR water limit exceeded
    Normal --> Restricted : Sudden microbiological pollution spike

    Restricted --> Warning : Water quality restored, ratio still 0.81 - 1.00
    Restricted --> Normal : Capacity and water quality both safe

    Normal : Open for standard tourism
    Normal : SDG 14 and SDG 8.9 balanced
    Warning : High crowding alert issued
    Warning : Boat anchoring and visitor monitoring increased
    Restricted : Temporary capacity cap or bathing advisory
    Restricted : Mandatory environmental response triggered
```