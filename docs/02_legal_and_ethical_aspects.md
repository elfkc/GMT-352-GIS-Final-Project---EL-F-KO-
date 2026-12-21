# 2. Legal and Ethical Aspects

---

## 1. Legal Framework in Türkiye

When I started designing a GIS system for sustainable coastal tourism in Türkiye, I realized that technical accuracy is not enough by itself. A geomatics engineer must also follow national laws, privacy rules, and official standards. Because of this, I checked the main Turkish laws related to coastlines, marine water, and personal data, and I decided how my database should respect each of them.

### 1.1 Coastal Law No. 3621 (*Kıyı Kanunu*)
In Türkiye, Coastal Law No. 3621 (*Kıyı Kanunu*) states that coastlines belong to the public and protects the shoreline edge line (*kıyı kenar çizgisi*) and coastal setback zones against illegal buildings. While planning my spatial queries, I decided to check how close tourism facilities are to sensitive coastal and marine boundaries so planners can see where coastal development puts heavy pressure on public shores.

### 1.2 Environmental Law No. 2872 (*Çevre Kanunu*) and Bathing Water Quality Regulation (*Yüzme Suyu Kalitesinin Yönetimine Dair Yönetmelik*)
Environmental Law No. 2872 (*Çevre Kanunu*) protects Special Environmental Protection Areas (ÖÇKB) and coastal ecosystems. In addition, the Bathing Water Quality Regulation (*Yüzme Suyu Kalitesinin Yönetimine Dair Yönetmelik*) defines the official microbiological limits for safe swimming water, such as *Escherichia coli* and *Intestinal enterococci*. Instead of choosing random limit numbers for my system, I decided to use these official national thresholds (*E. coli* > 500 CFU/100 mL and *Intestinal enterococci* > 200 CFU/100 mL) to flag unsafe water records in my database.

### 1.3 Personal Data Protection Law No. 6698 (*KVKK*)
Collecting location data about tourists or private boats can create serious legal problems under Personal Data Protection Law No. 6698 (*KVKK*) if a person can be identified. When I thought about this risk, I decided that my database will never store tourist names, phone signals, GPS tracks, or boat owner details. Instead, I designed the `tourism_activity_log` table to store only aggregated and anonymized daily totals (total visitor count and total boat count) at the coastal zone level.

---

## 2. Open-Source Data Licenses and Geospatial Standards

Because my project combines several open-source spatial datasets, I checked their license rules so that I use and share them legally:

- **OpenStreetMap (OSM):** Distributed under the Open Database License (ODbL). I decided to include clear attribution (`© OpenStreetMap contributors`) in my repository and final report, and keep any derived open datasets under the same open-sharing spirit.
- **Protected Planet (WDPA):** Free for educational and research use with proper credit to UNEP-WCMC and IUCN. I also noted that these polygons are for environmental analysis and cannot be used as official property or cadastral boundaries.
- **Copernicus Marine Service (CMEMS) & EMODnet:** Open and free for academic research with proper citation of the data providers.
- **TÜRÇEV Blue Flag & National Bathing Water Records:** Publicly available reference information used only for educational analysis, with clear attribution to TÜRÇEV and the relevant national ministries.

### Geospatial Standards (TUCBS, INSPIRE, and CRS)
To follow TUCBS (*Türkiye Ulusal Coğrafi Bilgi Sistemi*) and European INSPIRE principles, I decided to keep metadata clear and use standard Coordinate Reference Systems. All geometries will be stored in geographic coordinates (`EPSG:4326` – WGS 84) for compatibility. However, because distance and area calculations in degrees are not accurate, I decided to transform geometries into projected metric UTM zones—`EPSG:32635` (UTM Zone 35N) for western zones and `EPSG:32636` (UTM Zone 36N) for eastern zones—before running area, coastline length, or 500 m buffer calculations.

---

## 3. Ethical Principles

Besides legal rules, I wanted my project to follow clear engineering ethics:

1. **Location Privacy and Anti-Surveillance:**  
   My goal is to measure beach crowding and environmental pressure, not to watch or track individual visitors or local boat crews. Grouping numbers by day and coastal zone protects personal privacy by design.

2. **Spatial Data Bias and Fairness to Local Communities (SDG 8.9):**  
   While checking open data, I noticed that OpenStreetMap has much more detail in large tourist centers (like Bodrum, Çeşme, or Antalya) than in small coastal villages. If planners ignore this gap, small local businesses might be left out of sustainable tourism support. To be fair, I decided to document these data gaps openly in my final report.

3. **Transparency and Avoiding Greenwashing:**  
   In popular tourism regions, economic pressure can sometimes cause local groups to hide poor water quality or overcrowded beaches. To prevent this, I designed my SQL rules to apply the exact same carrying capacity and water quality thresholds to every coastal zone, showing `Warning` and `Restricted` flags openly.

4. **Integrity of Synthetic Data (`real` vs. `synthetic`):**  
   The project requires at least 200 rows per table, so I will combine real open-source records with structured synthetic records. Ethically, simulated data must never look like real field measurements. Because of this, I decided to add a `data_source` column (`'real'` or `'synthetic'`) to every single table in the database.

5. **Honesty About Map Scale and Positional Accuracy:**  
   Open coastal layers and satellite marine grids are very useful for regional planning and hotspot detection, but they do not have survey-grade cadastral accuracy. I will clearly explain these scale and accuracy limits in my report so that the maps are used only for planning and decision support, not for legal land disputes.