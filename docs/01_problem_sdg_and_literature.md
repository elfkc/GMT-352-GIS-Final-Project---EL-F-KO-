# 1. Problem Definition, UN SDGs, Real-World Examples, and Literature Review

---

## 1. Problem Definition

The İzmir – Muğla – Antalya coastline is one of the most popular coastal tourism regions in Türkiye. During the summer season, tourism brings important income and creates many jobs for local people. However, too many visitors, dense coastal hotels, marinas, and tour boats put heavy pressure on beaches, bathing water quality, and Marine Protected Areas (MPAs).

When I looked closely at this problem, I realized that the main issue is not only the high number of tourists. The core problem is the lack of an integrated spatial carrying capacity monitoring system. Today, the geospatial data needed to manage coastal tourism are stored in separate places: tourism facilities and beaches are on OpenStreetMap or local lists, protected marine borders are in Protected Planet (WDPA), and coastal water quality data are shared on separate national or satellite portals. Because these layers are not connected in one relational GIS database, local planners cannot easily see which coastal zones are overloaded before ecological damage happens.

To solve this problem, I decided to design a PostgreSQL/PostGIS spatial database that combines tourism activity, facility data, water quality measurements, and protected area boundaries. This system will help measure coastal carrying capacity and find high-risk zones along the İzmir – Muğla – Antalya coastline.

---

## 2. UN Sustainable Development Goals (SDG) Investigation

### 2.1 Why I Connected SDG 14, SDG 8, and SDG 12

When I started investigating the UN Sustainable Development Goals (SDGs), I first thought only about SDG 14 (Life Below Water) because my personal observations from coastal summer resorts were mainly about crowded beaches, boat traffic, and sea pollution.

However, while I was reading the official UN targets, I realized that coastal tourism is not only an environmental topic. It is also the main source of income and seasonal jobs for many towns in İzmir, Muğla, and Antalya. If we only focus on nature and ignore local people, the solution will not be realistic. On the other hand, if we only focus on money and ignore the sea, tourism will destroy the nature that attracts visitors. Because of this, I decided to connect three goals in my project: SDG 14, SDG 8, and SDG 12.

```mermaid
flowchart LR
    ST["Sustainable Coastal Tourism GIS - Izmir, Mugla, Antalya"] --> G14["SDG 14: Life Below Water"]
    ST --> G8["SDG 8: Decent Work and Economic Growth"]
    ST --> G12["SDG 12: Responsible Consumption and Production"]

    G14 --> I14_1["14.1.1 Marine Pollution -> Water Quality Logs"]
    G14 --> I14_5["14.5.1 Protected Areas -> MPA / OCKB Polygons"]
    G14 --> I14_7["14.7 Marine Benefits -> Combined with SDG 8.9"]

    G8 --> I8_9["8.9.1 & 8.9.2 Tourism Economy & Jobs -> Facility & Blue Flag Data"]
    G12 --> I12_b["12.b.1 Monitoring Tools -> PostGIS Decision-Support Database"]
```

### 2.2 Official UN SDG Targets, Indicators, and How My System Measures Them

#### A. SDG 14: Life Below Water
*Official Goal: Conserve and sustainably use the oceans, seas and marine resources for sustainable development.*

- **Target 14.1:** By 2025, prevent and significantly reduce marine pollution of all kinds, in particular from land-based activities, including marine debris and nutrient pollution.
  - **Indicator 14.1.1:** (a) Index of coastal eutrophication; and (b) plastic debris density.
  - *How my system contributes:* I decided to store time-stamped water quality measurements (*chlorophyll-a*, *turbidity*, *Escherichia coli*, and *Intestinal enterococci*) at coastal monitoring stations. By comparing these records with nearby crowded zones and marinas, the system can detect rising coastal pollution risks.
- **Target 14.5:** By 2020, conserve at least 10 per cent of coastal and marine areas, consistent with national and international law and based on the best available scientific information.
  - **Indicator 14.5.1:** Coverage of protected areas in relation to marine areas.
  - *How my system contributes:* My study area includes critical Special Environmental Protection Areas (ÖÇKB) and Marine Protected Areas such as Foça, Gökova, Fethiye–Göcek, and Kaş–Kekova. I decided to store these official boundaries as polygons and run spatial buffer checks (500 m) to see which tourism facilities put pressure on protected areas.
- **Target 14.7:** By 2030, increase the economic benefits to small island developing States and least developed countries from the sustainable use of marine resources, including through sustainable management of fisheries, aquaculture and tourism.
  - **Indicator 14.7.1:** Sustainable fisheries as a proportion of GDP in small island developing States, least developed countries and all countries.
  - *My design decision:* Although Target 14.7 mentions tourism, its official indicator (14.7.1) only measures fisheries. So, I decided to combine Target 14.7 with SDG 8.9 to properly measure sustainable marine tourism benefits.

#### B. SDG 8: Decent Work and Economic Growth
*Official Goal: Promote sustained, inclusive and sustainable economic growth, full and productive employment and decent work for all.*

- **Target 8.9:** By 2030, devise and implement policies to promote sustainable tourism that creates jobs and promotes local culture and products.
  - **Indicator 8.9.1:** Tourism direct GDP as a proportion of total GDP and in growth rate.
  - **Indicator 8.9.2:** Employed persons in the tourism industries.
  - *How my system contributes:* In the `tourism_facility` table, I will store local employee counts, estimated seasonal revenue, and **Blue Flag** eco-certification status. This helps planners see which coastal zones create strong local jobs while staying within environmental limits.

#### C. SDG 12: Responsible Consumption and Production
*Official Goal: Ensure sustainable consumption and production patterns.*

- **Target 12.b:** Develop and implement tools to monitor sustainable development impacts for sustainable tourism that creates jobs and promotes local culture and products.
  - **Indicator 12.b.1:** Implementation of standard accounting tools to monitor the economic and environmental aspects of tourism sustainability.
  - *How my system contributes:* My relational PostGIS database and SQL queries directly work as a structured monitoring tool that tracks both environmental state and economic tourism activity in one place.

---

## 3. Existing Real-World Coastal Sustainability Examples

Before choosing a scientific paper for my methodology, I wanted to check if other coastal regions in the world and in Türkiye already use data and GIS for sustainable coastal tourism. Looking at real examples helped me understand what works well and what is still missing.

1. **Spain – Balearic Islands (Mallorca, Menorca, Ibiza, Formentera):**
   - *Context:* The Balearic Islands are famous Mediterranean destinations that face very heavy summer crowding, freshwater shortages, and high coastal waste.
   - *What they do:* Local authorities created the Balearic Islands Data Space and coastal spatial monitoring platforms. They combine tourism statistics, land-use maps, and beach occupancy data to monitor carrying capacity and guide visitors away from overcrowded beaches.

2. **Croatia – Dubrovnik ("Respect the City" & Adriatic Coastal Management):**
   - *Context:* Dubrovnik is a coastal heritage city on the Adriatic Sea that experienced extreme overtourism from cruise ships and daily visitors.
   - *What they do:* The city launched the "Respect the City" sustainable tourism strategy. They use spatial visitor-counting systems, cruise ship scheduling limits, and coastal GIS monitoring to keep visitor density within safe carrying capacity thresholds.

3. **Mediterranean Regional Framework – Barcelona Convention (UNEP/MAP):**
   - *Context:* Mediterranean countries share the same sea and face similar threats from mass coastal tourism and climate change.
   - *What they do:* Under the Convention for the Protection of the Marine Environment and the Coastal Region of the Mediterranean (Barcelona Convention), UNEP/MAP developed guidelines for Integrated Coastal Zone Management (ICZM) and Tourism Carrying Capacity Assessment (TCCA) to help Mediterranean countries protect their coastlines.

4. **Türkiye – National Sustainable Tourism Program & TÜRÇEV Blue Flag:**
   - *What is done today:* Türkiye started a mandatory National Sustainable Tourism Program through the Ministry of Culture and Tourism and TGA in partnership with the Global Sustainable Tourism Council (GSTC). Also, TÜRÇEV (Türkiye Çevre Eğitim Vakfı) manages the Blue Flag program, and the Ministry of Health monitors national bathing water quality.
   - *The gap I noticed:* These programs are very useful, but they mostly work separately. There is still a need for a unified, open-source spatial database at the local coastal zone level that links tourism capacity, Blue Flag facilities, water quality, and protected areas together.

---

## 4. Scopus Literature Review and Design Integration

### 4.1 Selected Scopus Paper

After reviewing real-world examples, I looked for a peer-reviewed Scopus article that turns Tourism Carrying Capacity (TCC) into a clear, measurable GIS model for Mediterranean coasts. I selected the following paper:

- **Citation:** Leka, A., Lagarias, A., Panagiotopoulou, M., & Stratigea, A. (2022). *Development of a Tourism Carrying Capacity Index (TCCI) for sustainable management of coastal areas in Mediterranean islands – Case study Naxos, Greece*. Ocean & Coastal Management, Vol. 216, Article 105978. DOI: `10.1016/j.ocecoaman.2021.105978`

I chose this paper because Naxos Island in the Aegean Sea has very similar climate, mass coastal tourism patterns, and environmental pressures to the İzmir – Muğla – Antalya coastline.

### 4.2 Summary of Paper Findings

In this study, the authors built an operational Tourism Carrying Capacity Index (TCCI) based on the Pressure–State–Response (PSR) conceptual framework. They organized the index into four main variables— Climate/Atmosphere (V1), Water Resources (V2), Land Resources (V3), and Quality of Management (V4)—supported by 12 sub-variables (S1–S12).

Using GIS and open-source spatial datasets—CORINE Land Cover (CLC, 2000–2018) and the Global Human Settlement Layer (GHSL, 1975–2014)—they analyzed coastal urbanization and sprawl. Their key findings are:
1. **Coastal Strip Concentration (0–1 km):** Built-up areas in Naxos expanded by 32% between 1975 and 2014, and in 2014 more than 57% of all built-up land was concentrated within 0–1 km from the coastline.
2. **Multi-Dimensional Assessment:** Carrying capacity cannot be measured only by counting tourists; environmental, infrastructure, and management indicators must be evaluated together across spatial zones.
3. **Policy Response Scenarios:** The authors tested two weighting scenarios— Scenario I (Looser response: 75% Pressure-State, 25% Response) and Scenario II (Stricter response: 60% Pressure-State, 40% Response)—showing how stronger local management policies can improve a destination's sustainability score.

### 4.3 How I Utilized These Findings in My System Design

I directly applied four ideas from Leka et al. (2022) when designing my database and PostGIS queries:

1. **Multi-Dimensional Relational Schema:** Instead of storing only tourist points, I designed six connected tables that bring together environmental state (`protected_area`, `monitoring_station`, `water_quality_log`), tourism pressure and capacity (`coastal_zone`, `tourism_activity_log`), and socioeconomic/management factors (`tourism_facility` with Blue Flag status, jobs, and revenue).
2. **Pressure–State–Response (PSR) Logic in SQL:** I structured my database rules directly around the PSR model:
   - *Pressure:* Tourism facilities, daily visitor and boat counts, estimated solid waste, and capacity ratio (`visitor_count / rcc_daily`).
   - *State:* Marine Protected Area boundaries and bathing water quality measurements (*chlorophyll-a*, *turbidity*, *E. coli*, *Intestinal enterococci*).
   - *Response:* Automated coastal zone status flags (`Normal`, `Warning`, `Restricted`) and 500 m spatial protection buffers around sensitive areas.
3. **Near-Shore Hotspot Detection:** Inspired by the paper's finding that tourism pressure concentrates heavily near the shoreline (0–1 km strip), my spatial queries evaluate facility density and buffer violations close to the coast and protected marine zones.
4. **Scenario-Based Threshold Evaluation:** Just as Leka et al. (2022) compared looser and stricter management responses, my SQL queries allow planners to test how stricter capacity or water quality thresholds change the number of coastal zones marked as `Warning` or `Restricted`.