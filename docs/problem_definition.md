# Problem Definition, Geospatial Process, and Scopus Literature Foundation

**Study Area:** İzmir – Muğla – Antalya Aegean and Mediterranean Coastline, Türkiye

---

## 1. Problem Definition

The İzmir – Muğla – Antalya Aegean and Mediterranean coastline is one of the busiest tourism regions in Türkiye. While coastal tourism brings important income and creates many local jobs, high seasonal numbers of tourists, hotels, marinas, and tour boats also create heavy pressure on coastal ecosystems, marine protected areas, and bathing water quality .

Currently, the geospatial data needed to manage this balance are kept in separate systems. Tourism facilities and beaches are listed in OpenStreetMap or local registries, protected marine zones are stored in Protected Planet (WDPA) and boundaries, and coastal water data are published separately by Copernicus Marine and national monitoring portals. Because there is no unified spatial database connecting these layers, coastal planners cannot easily see where tourism activity exceeds environmental carrying capacity. The aim of this project is to combine these open-source datasets in one GIS database to analyze coastal pressure and support sustainable tourism decisions.

---

## 2. Complex Geospatial Engineering Process

Instead of creating only a simple static map, this project follows a multi-step geospatial engineering workflow planned for Weeks 2 and 3:

1. **Integrating Heterogeneous Spatial Data:** Combining vector point features (tourism facilities, marinas, water monitoring stations), polygon layers (coastal management zones, marine protected area), and gridded marine data (satellite chlorophyll-a and turbidity) into one relational database.
2. **Coordinate Reference System (CRS) Transformation:** Storing spatial data in geographic coordinates (`EPSG:4326`) for compatibility, and transforming geometries into projected metric coordinates (UTM Zones `EPSG:3857`) for accurate area, coastline length, and distance calculations.
3. **Spatial Analysis and Carrying Capacity Modeling in SQL:** Designing relational spatial queries in PostGIS (such as overlap checks, buffer zones around protected habitats, and carrying capacity ratios) to detect high-pressure or high-risk coastal segments.
4. **Multi-Stakeholder and SDG Decision Support:** Turning query outputs into clear, measurable information that helps municipal planners, environmental specialists, local tourism operators, and tourists monitor progress toward SDG 14, SDG 8, and SDG 12.

---

## 3. Scopus Literature Review and Design Integration

- **Selected Scopus Paper:**  
  Leka, A., Lagarias, A., Panagiotopoulou, M., & Stratigea, A. (2022). *Development of a Tourism Carrying Capacity Index (TCCI) for sustainable management of coastal areas in Mediterranean islands – Case study Naxos, Greece*. **Ocean & Coastal Management**, Vol. 216, Article 105978. DOI: `10.1016/j.ocecoaman.2021.105978`

- **Summary of Findings:**  
  This paper studies how Mediterranean coastal destinations face serious overcrowding, resource overuse, and environmental stress during the summer season. Using GIS and open spatial datasets (such as CORINE Land Cover and the Global Human Settlement Layer) under the Pressure–State–Response framework, the authors built a Tourism Carrying Capacity Index . Their results show that measuring tourism sustainability requires combining environmental, infrastructure, and socioeconomic indicators together in GIS rather than only counting visitor numbers.

- **How I Plan to Use These Findings in My Design:**  
  Following the PSR approach from this paper, my Week 2 database schema and Week 3 SQL queries will not store only tourist facility locations. Instead, I plan to connect Pressure layers (facilities, visitor and boat counts), State layers (marine protected areas and water quality measurements), and Response indicators (zone status flags such as `Normal`, `Warning`, or `Restricted`) in the same GIS model. This will help identify which coastal zones along İzmir, Muğla, and Antalya are close to or above their sustainable limits.