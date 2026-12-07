# GMT 352 – Geographical Information Systems Final Project


- **Institution:** Hacettepe University, Department of Geomatics Engineering
- **Course:** GMT 352 – Geographical Information Systems
- **Student:** Elif Koç
- **Study Area:** Sustainable Coastal & Marine Tourism Carrying Capacity GIS (İzmir – Muğla – Antalya)

---

## 1. Project Overview

This repository contains my final project for GMT 352 – Geographical Information Systems. The aim of this project is to design and build a relational spatial database to support sustainable coastal and marine tourism along the İzmir – Muğla – Antalya coastline in Türkiye.

High seasonal tourism brings important local jobs and income, but it also puts heavy pressure on beaches, bathing water quality, and Marine Protected Areas (ÖÇKB / MPA). Following the Pressure–State–Response (PSR) approach from Leka et al. (2022), my system combines open-source spatial datasets to measure carrying capacity, detect environmental risks, and evaluate key UN Sustainable Development Goals (SDG 14, SDG 8, and SDG 12).

---

## 2. Sustainable Development Goals Visual Overview

```mermaid
flowchart LR
    ST["Sustainable Coastal Tourism - Izmir, Mugla, Antalya"] --> G14["SDG 14: Life Below Water"]
    ST --> G8["SDG 8: Decent Work and Economic Growth"]
    ST --> G12["SDG 12: Responsible Consumption and Production"]

    G14 --> I14_1["14.1.1 Water Pollution -> Satellite & Beach Water Data"]
    G14 --> I14_5["14.5.1 Protected Areas -> MPA & OCKB Boundaries"]
    G14 --> I14_7["14.7 Marine Benefits -> Combined with SDG 8.9"]

    G8 --> I8_9["8.9.1 and 8.9.2 Tourism Economy and Jobs -> Facility & Blue Flag Data"]
    G12 --> I12_b["12.b.1 Monitoring Tool -> Planned GIS Evaluation System"]
```

---

## 3. Data Sources & Geomatics Standards

- **Open-Source Datasets:**
  - **OpenStreetMap (OSM):** Coastal tourism facilities, hotels, marinas, beaches, and dive centers.
  - **Protected Planet (WDPA):** Official polygon boundaries of Marine Protected Areas and ÖÇKB zones.
  - **Copernicus Marine Service (CMEMS) & EMODnet:** Satellite marine water indicators (chlorophyll-a, turbidity) and seabed habitat layers.
  - **TÜRÇEV Blue Flag & National Bathing Water Records:** Eco-certified beaches/marinas and national microbiological water quality benchmarks.
- **Technical & Legal Standards:**
  - **Spatial Database:** PostgreSQL with PostGIS extension (`GiST` spatial indexing and `ST_IsValid` geometry checks).
  - **Coordinate Reference Systems (CRS):** Storage in `EPSG:4326` (WGS 84) and metric spatial calculations in UTM Zones `EPSG:32635` and `EPSG:32636` (aligned with TUCBS and INSPIRE principles).
  - **Privacy & Data Ethics:** Fully compliant with Turkish Personal Data Protection Law No. 6698 (**KVKK**) by storing only aggregated, anonymized zone-level visitor and boat counts, and clearly labeling `real` vs. `synthetic` records.

---

## 4. Repository Structure (Week 1 )

- **UN Sustainable Development Goals (SDG) Investigation :**
- Investigation of UN SDG 14, SDG 8, and SDG 12 targets/indicators, Mediterranean case examples (Spain & Türkiye), and planned GIS workflow.
- **Problem Definition, Geospatial Process, and Scopus Literature Foundation:**
- Problem statement, multi-step geospatial engineering workflow, and Scopus literature integration (Leka et al., 2022).
- **Legal and Ethical Aspects:**
- National legal framework (Laws No. 3621, 2872, and 6698), open-data licenses, geospatial standards, and ethical principles.
- ** Requirements Ready – I: Mini-World, Stakeholders, Data Sources, and Initial Requirements:**
- Mini-world definition, 5 stakeholder groups, open-source data plan, and Functional / Non-Functional Requirements.

---
