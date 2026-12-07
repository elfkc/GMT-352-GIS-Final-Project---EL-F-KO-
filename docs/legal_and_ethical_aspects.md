# Legal and Ethical Aspects
---
## 1. Legal Aspects

When designing a GIS system for coastal sustainable tourism in Türkiye, several national laws, privacy rules, and open-data licenses must be respected:

1. **Coastal Law No. 3621 (*Kıyı Kanunu*):**  
   In Türkiye, coastlines are open to the public, and Coastal Law No. 3621 protects the shoreline edge line (*kıyı kenar çizgisi*) and coastal setback zones against illegal construction. In this project, spatial checks near beaches and resorts must respect these legal coastal protection rules.

2. **Environmental Law No. 2872 (*Çevre Kanunu*) and Bathing Water Quality Regulation (*Yüzme Suyu Kalitesinin Yönetimine Dair Yönetmelik*):**  
   Turkish environmental law regulates Special Environmental Protection Areas (ÖÇKB) and sets legal microbiological limits (such as *Escherichia coli* and *Intestinal enterococci*) for bathing water. Any water quality thresholds used in the planned GIS database must follow these official national standards.

3. **Personal Data Protection Law No. 6698 (KVKK) and Privacy:**  
   Collecting location data about tourists or private boats can create serious privacy risks under KVKK if individuals can be identified. For this reason, the planned system will never collect or store personal tourist names, mobile phone signals, or individual boat owner details. All visitor and boat activity counts will be stored only as aggregated and anonymized numbers at the coastal zone or facility level.

4. **Open-Source Data Licensing and Attribution:**  
   - **OpenStreetMap (OSM):** Uses the Open Database License (ODbL). I must add clear credit (`© OpenStreetMap contributors`) and share any public derived data under the same license.  
   - **Copernicus Marine Service & EMODnet:** Free to use for research and education. I only need to cite the data providers clearly.  
   - **Protected Planet (WDPA):** Free for education and research if I credit UNEP-WCMC and IUCN. These boundaries cannot be used as official property borders.  
   - **TÜRÇEV Blue Flag & National Bathing Water Data:** Public data used only for educational analysis. I will cite TÜRÇEV and the official institutions clearly.

5. **Geospatial Standards (TUCBS and INSPIRE):**  
   All datasets will follow national (TUCBS / TUREF) and European (INSPIRE) standards. I will use clear metadata and standard Coordinate Reference Systems: `EPSG:4326` for storage, and metric UTM projections (`EPSG:32635` / `EPSG:32636`) for distance and area calculations.

---

## 2. Ethical Aspects

Besides legal rules, a good Geomatics Engineering project must follow ethical rules:

1. **Location Privacy and Anti-Surveillance:**  
   This GIS project will measure beach crowding, not track individual tourists or local boat crews. Grouping data by day and coastal zone protects personal privacy.

2. **Spatial Data Bias and Fairness to Local Communities (SDG 8.9):**  
   Open maps like OpenStreetMap have more details in big tourist cities (like Bodrum or Antalya) than in small villages. If I ignore this gap, small local businesses may be overlooked. To be fair, I will clearly note where open data is incomplete.

3. **Transparency and Avoiding Greenwashing:**  
   In busy tourism areas, economic pressure can sometimes lead to hiding dirty water or overcrowding. To prevent this, my system will use the same environmental limits for every zone and show all warnings openly.

4. **Integrity of Synthetic Data and Model Transparency:**  
   To reach at least 200 rows per table, I will combine real open data with synthetic records. Every row will have a source label (`real` or `synthetic`). This ensures simulated numbers are never confused with real measurements.

5. **Honesty About Map Scale and Positional Accuracy:**  
   Open coastal layers and satellite grids are good for regional planning, not for legal property or cadastral decisions. I will clearly state these accuracy limits in my final report so the maps are not misused.