# UN Sustainable Development Goals (SDG) Investigation
  

**Study Area:** İzmir – Muğla – Antalya Aegean and Mediterranean Coastline, Türkiye  
---

## 1. Why Sustainable Tourism Connects SDG 14, SDG 8, and SDG 12

When I started researching the UN Sustainable Development Goals (SDGs), I first chose Sustainable Tourism under SDG 14 (Life Below Water). During my research, I noticed that sustainable tourism is also placed under SDG 8 (Decent Work and Economic Growth) and SDG 12 (Responsible Consumption and Production). This is because tourism is connected to both the economy and the environment.

Along the İzmir – Muğla – Antalya coastline, tourism is very important for local income and creates many jobs (SDG 8.9). However, when too many tourists, hotels, and boats use the same coastal areas in summer, it causes crowding, waste, and damage to marine life (SDG 14). For this reason, we need a Geographical Information System that helps protect the sea while supporting sustainable tourism jobs.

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

## 3. Official UN SDG Targets & Indicators

### A. SDG 14: Life Below Water
*Official Goal: Conserve and sustainably use the oceans, seas and marine resources for sustainable development.*

- **Target 14.1:** By 2025, prevent and significantly reduce marine pollution of all kinds, in particular from land-based activities, including marine debris and nutrient pollution.
  - **Indicator 14.1.1:** (a) Index of coastal eutrophication; and (b) plastic debris density.
  - *My comment for our study area:* Busy tourist resorts and marinas can increase wastewater and waste in coastal waters. Monitoring water quality values (like chlorophyll-a, turbidity, and *E. coli*) helps us see where pollution risk is high.

- **Target 14.5:** By 2020, conserve at least 10 per cent of coastal and marine areas, consistent with national and international law and based on the best available scientific information.
  - **Indicator 14.5.1:** Coverage of protected areas in relation to marine areas.
  - *My comment for our study area:* İzmir, Muğla, and Antalya have important Special Environmental Protection Areas (ÖÇKB) and Marine Protected Areas, such as Foça, Gökova, Fethiye–Göcek, and Kaş–Kekova. Our system can check if tourism facilities are too close to these protected zones.

- **Target 14.7:** By 2030, increase the economic benefits to small island developing States and least developed countries from the sustainable use of marine resources, including through sustainable management of fisheries, aquaculture and tourism.
  - **Indicator 14.7.1:** Sustainable fisheries as a proportion of GDP in small island developing States, least developed countries and all countries.
  - *Important note:* Even though Target 14.7 mentions tourism, the official indicator (14.7.1) only measures sustainable fisheries. Because of this, we cannot measure marine tourism with 14.7.1 alone. Instead, we combine Target 14.7 with **SDG 8.9** (for tourism economy and jobs) and **SDG 14.1 / 14.5** (for marine protection).

### B. SDG 8: Decent Work and Economic Growth
*Official Goal: Promote sustained, inclusive and sustainable economic growth, full and productive employment and decent work for all.*

- **Target 8.9:** By 2030, devise and implement policies to promote sustainable tourism that creates jobs and promotes local culture and products.
  - **Indicator 8.9.1:** Tourism direct GDP as a proportion of total GDP and in growth rate.
  - **Indicator 8.9.2:** Employed persons in the tourism industries.
  - *My comment for our study area:* By collecting data on tourism facilities, eco-certifications (such as Blue Flag), local employees, and seasonal capacity, we can see which coastal zones create sustainable local jobs without harming nature.

### C. SDG 12: Responsible Consumption and Production
*Official Goal: Ensure sustainable consumption and production patterns.*

- **Target 12.b:** Develop and implement tools to monitor sustainable development impacts for sustainable tourism that creates jobs and promotes local culture and products.
  - **Indicator 12.b.1:** Implementation of standard accounting tools to monitor the economic and environmental aspects of tourism sustainability.
  - *My comment for our study area:* The PostgreSQL/PostGIS spatial database I plan to build will work directly as a monitoring tool for both environmental and economic impacts.

---
## 4. Existing Country Examples and Our Planned GIS Workflow

### 4.1 How Spain and Türkiye Address Coastal Sustainable Tourism with GIS
Before building our own system, I examined how other Mediterranean countries and Türkiye solve coastal sustainable tourism problems using spatial data and GIS:

- **Spain (Balearic Islands — Mallorca, Menorca, Ibiza, Formentera):**
  - *Problem:* High seasonal visitor numbers putting stress on beaches, limited freshwater supplies, and coastal waste systems.
  - *Data Used:* Tourism statistics, land-planning cartography, and environmental/beach monitoring data shared through the Balearic Islands Data Space.
  - *GIS System:* Spatial monitoring platforms and beach occupancy forecasting tools that help local authorities manage coastal carrying capacity dynamically.

- **Türkiye:**
  - *Current Actions:* Türkiye launched a mandatory national Sustainable Tourism Program through the Ministry of Culture and Tourism and TGA in partnership with the Global Sustainable Tourism Council (GSTC). In addition, TÜRÇEV (Blue Flag) tracks beach management and coastal bathing water quality  across coastline.

### 4.2 Planned GIS Workflow
My plan for the next weeks has four main steps:

1. **Collecting Open-Source Data:** I will gather free spatial data for the İzmir – Muğla – Antalya coastline, including tourism facilities and beaches (OpenStreetMap), Marine Protected Area boundaries and  coastal water indicators.
2. **Building a Spatial Database in SQL (PostGIS):** In Week 2 and Week 3, I will design relational spatial tables and load the open datasets.
3. **Writing Spatial Analysis and Problem-Solving Queries:** I will create targeted SQL queries linked directly to my selected SDG indicators—for example, checking how close facilities are to protected marine areas , comparing water pollution points with crowded marinas , and calculating sustainable local jobs and capacity per coastal zone.
4. **Evaluating Results:** Finally, I will check whether open-source data alone is enough to solve these problems in Türkiye and discuss the strengths and gaps of our system in the final report.