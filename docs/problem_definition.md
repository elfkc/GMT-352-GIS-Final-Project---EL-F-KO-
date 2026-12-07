# Problem Definition, Geospatial Process, and Scopus Literature Foundation
---

## 1. Problem Definition

The İzmir – Muğla – Antalya Aegean and Mediterranean coastline is one of the busiest tourism regions in Türkiye. Coastal tourism brings important income and creates many local jobs. However, high seasonal numbers of tourists, hotels, marinas, and tour boats put heavy pressure on coastal ecosystems, marine protected areas, and bathing water quality.

Currently, the geospatial data needed to manage this balance are stored in separate systems. Tourism facilities and beaches are listed in OpenStreetMap or local registries, protected marine zones are stored as polygon boundaries in Protected Planet (WDPA), and coastal water data are published separately by Copernicus Marine and national portals. Because there is no unified spatial database connecting these layers, coastal planners cannot easily see where tourism activity exceeds environmental carrying capacity. The aim of this project is to combine these open-source datasets in one GIS database to analyze coastal pressure, measure key UN SDG indicators (14.1.1, 14.5.1, 8.9.1, 8.9.2, and 12.b.1), and support sustainable tourism decisions.

---

## 2. Complex Geospatial Engineering Process

Instead of creating a simple static map, I will follow a multi-step geospatial engineering workflow planned for Weeks 2 and 3:

1. **Integrating Heterogeneous Spatial Data:** I will combine vector point features (tourism facilities, marinas, water monitoring stations), polygon layers (coastal management zones, marine protected areas), and gridded marine data (satellite chlorophyll-a and turbidity sampled by zone) into one relational database.
2. **Coordinate Reference System (CRS) Transformation:** I will store spatial data in geographic coordinates (`EPSG:4326`) for compatibility, and transform geometries into projected metric UTM coordinates (`EPSG:32635` and `EPSG:32636`) for accurate area, coastline length, and distance calculations.
3. **Spatial Analysis and Carrying Capacity Modeling in SQL:** I will design relational spatial queries in PostGIS (such as intersection checks, buffer zones around protected habitats, and carrying capacity ratios) to detect high-pressure or high-risk coastal segments.
4. **Multi-Stakeholder and SDG Decision Support:** I will turn SQL query outputs into clear, measurable results that help municipal planners, environmental specialists, local tourism operators, and tourists track progress toward SDG 14, SDG 8, and SDG 12.

---

## 3. Scopus Literature Review and Design Integration

- **Selected Scopus Paper:**  
  Leka, A., Lagarias, A., Panagiotopoulou, M., & Stratigea, A. (2022). *Development of a Tourism Carrying Capacity Index (TCCI) for sustainable management of coastal areas in Mediterranean islands – Case study Naxos, Greece*. **Ocean & Coastal Management**, Vol. 216, Article 105978. DOI: `10.1016/j.ocecoaman.2021.105978`

- **Summary of Findings:**  
  This paper examines how Mediterranean coastal destinations face heavy seasonal tourism pressure during summer, which causes overcrowding, infrastructure strain, and environmental stress in specific coastal hotspots. Using GIS and open spatial datasets (such as CORINE Land Cover and the Global Human Settlement Layer) under the Pressure–State–Response (PSR) framework, the authors built a composite Tourism Carrying Capacity Index (TCCI). Their findings show that sustainable tourism cannot be measured only by total visitor numbers; planners must combine environmental, infrastructure, and socioeconomic indicators across spatial zones.

- **How I Plan to Use These Findings in My Design:**  
  I will directly apply three methodological findings from this paper in my Week 2 database schema and Week 3 PostGIS queries:
  1. **Multi-Dimensional Data Structure (Environmental, Infrastructure, and Socioeconomic):** Instead of storing only tourist locations, my relational database will combine environmental state layers (marine protected areas and water quality), tourism infrastructure and crowding data (facilities, marinas, visitor/boat counts, and `PCC` / `RCC` capacity values), and socioeconomic indicators (local employees, seasonal income, and Blue Flag status).
  2. **Pressure–State–Response (PSR) Modeling in PostGIS:** I will structure my database logic around the PSR framework:
     - *Pressure:* Tourism facilities, seasonal visitor and boat logs, and carrying capacity usage ratios.
     - *State:* Marine Protected Area (`WDPA` / ÖÇKB) boundaries and water quality measurements (chlorophyll-a, turbidity, *E. coli*, and *Intestinal enterococci*).
     - *Response:* Automated SQL zone status flags (`Normal`, `Warning`, or `Restricted`) and spatial buffer rules (such as 500 m protection buffers around sensitive habitats).
  3. **Zone-Level Hotspot Detection:** Just as Leka et al. (2022) compared carrying capacity across spatial zones in Naxos to locate high-stress coastal areas, I will write spatial aggregation queries in PostGIS to compare pressure levels and water quality risks across coastal management zones in İzmir, Muğla, and Antalya.