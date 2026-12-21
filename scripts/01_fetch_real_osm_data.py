import json
import os
import time
import requests

# Official Overpass mirrors + backup server
OVERPASS_URLS = [
    "https://lz4.overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

HEADERS = {
    "User-Agent": "GMT352-Hacettepe-GIS-Student-Project/1.0 (educational use)"
}

COASTAL_HUBS = [
    ("Çeşme", "İzmir", (38.24, 26.22, 38.36, 26.42)),
    ("Foça", "İzmir", (38.62, 26.70, 38.72, 26.82)),
    ("Kuşadası-Selçuk", "İzmir", (37.82, 27.20, 37.96, 27.32)),
    ("Bodrum", "Muğla", (36.98, 27.25, 37.12, 27.52)),
    ("Marmaris-Gökova", "Muğla", (36.80, 28.20, 37.06, 28.40)),
    ("Fethiye-Göcek", "Muğla", (36.54, 28.90, 36.78, 29.18)),
    ("Kaş-Kekova", "Antalya", (36.15, 29.58, 36.24, 29.92)),
    ("Kemer", "Antalya", (36.52, 30.52, 36.68, 30.62)),
    ("Alanya", "Antalya", (36.50, 31.92, 36.58, 32.08)),
]

PROVINCE_CORRIDORS = [
    ("İzmir", (37.80, 26.20, 38.95, 27.35)),
    ("Muğla", (36.50, 27.20, 37.35, 29.25)),
    ("Antalya", (36.05, 29.25, 36.95, 32.45)),
]


def existing_feature_count(filepath):
    """Return number of features if GeoJSON already exists and is valid."""
    if not os.path.exists(filepath):
        return 0
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return len(json.load(f).get("features", []))
    except (OSError, json.JSONDecodeError):
        return 0


def run_overpass(query):
    """Send query to Overpass mirrors with safe JSON check and retry."""
    for url in OVERPASS_URLS:
        host = url.split("/")[2]
        try:
            resp = requests.post(url, data={"data": query}, headers=HEADERS, timeout=(15, 45))
            if resp.status_code == 200 and resp.text.lstrip().startswith("{"):
                return resp.json().get("elements", [])
            print(f"    [Info] {host} returned HTTP {resp.status_code} (or non-JSON), trying next...")
        except requests.RequestException as err:
            print(f"    [Info] {host} error ({type(err).__name__}), trying next...")
        time.sleep(2.0)
    return []


def classify_facility(tags):
    if tags.get("leisure") == "marina":
        return "marina"
    if tags.get("natural") == "beach":
        return "beach"
    if tags.get("sport") == "scuba_diving" or tags.get("shop") == "scuba_diving":
        return "dive_center"
    if tags.get("tourism") in ("hotel", "resort"):
        return "hotel"
    return None


def fetch_facilities():
    """Layer 1: Fetch real OSM tourism facilities if not already downloaded."""
    fac_path = os.path.join("data", "osm_facilities_real.geojson")
    current = existing_feature_count(fac_path)
    if current >= 200:
        print(f"\n[Layer 1/3] Skipped: '{fac_path}' already has {current} real facilities.")
        return None

    print("\n[Layer 1/3] Fetching real OSM tourism facilities...")
    features, seen = [], set()
    for hub_name, province, (s, w, n, e) in COASTAL_HUBS:
        query = f"""
        [out:json][timeout:25];
        (
          node["tourism"="hotel"]({s},{w},{n},{e});
          node["leisure"="marina"]({s},{w},{n},{e});
          node["natural"="beach"]({s},{w},{n},{e});
          node["sport"="scuba_diving"]({s},{w},{n},{e});
        );
        out 80;
        """
        elements = run_overpass(query)
        added = 0
        for el in elements:
            uid = f"node_{el['id']}"
            if uid in seen:
                continue
            tags = el.get("tags", {})
            ftype = classify_facility(tags)
            lat, lon = el.get("lat"), el.get("lon")
            if not ftype or lat is None or lon is None:
                continue
            seen.add(uid)
            name = tags.get("name") or f"OSM {ftype.title()} ({hub_name})"
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(float(lon), 6), round(float(lat), 6)]},
                "properties": {
                    "osm_id": uid,
                    "facility_name": name[:140],
                    "facility_type": ftype,
                    "hub_name": hub_name,
                    "province": province,
                    "data_source": "real",
                },
            })
            added += 1
        print(f"  -> {hub_name} ({province}): {added} facilities")
        time.sleep(2.5)
    return features


def fetch_coastal_zones():
    """Layer 2: Fetch real named bays, capes, and beaches for coastal management zones."""
    print("\n[Layer 2/3] Fetching real OSM coastal bays, capes, and beaches...")
    features, seen = [], set()

    for province, (s, w, n, e) in PROVINCE_CORRIDORS:
        query = f"""
        [out:json][timeout:30];
        (
          node["natural"="bay"]["name"]({s},{w},{n},{e});
          node["natural"="cape"]["name"]({s},{w},{n},{e});
          node["natural"="beach"]["name"]({s},{w},{n},{e});
        );
        out 100;
        """
        elements = run_overpass(query)
        added = 0
        for el in elements:
            uid = f"node_{el['id']}"
            if uid in seen:
                continue
            tags = el.get("tags", {})
            name = tags.get("name")
            lat, lon = el.get("lat"), el.get("lon")
            if not name or lat is None or lon is None:
                continue
            seen.add(uid)
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(float(lon), 6), round(float(lat), 6)]},
                "properties": {
                    "osm_id": uid,
                    "zone_name": name[:115],
                    "feature_kind": tags.get("natural", "coastal"),
                    "province": province,
                    "data_source": "real",
                },
            })
            added += 1
        print(f"  -> {province}: {added} real named coastal locations")
        time.sleep(3.0)

    return features


def fetch_protected_areas():
    """Layer 3: Fetch real OSM protected areas, national parks, and nature reserves."""
    print("\n[Layer 3/3] Fetching real OSM protected areas and nature reserves...")
    features, seen = [], set()

    for province, (s, w, n, e) in PROVINCE_CORRIDORS:
        query = f"""
        [out:json][timeout:30];
        (
          way["boundary"="protected_area"]({s},{w},{n},{e});
          relation["boundary"="protected_area"]({s},{w},{n},{e});
          way["boundary"="national_park"]({s},{w},{n},{e});
          relation["boundary"="national_park"]({s},{w},{n},{e});
          way["leisure"="nature_reserve"]({s},{w},{n},{e});
        );
        out bb 80;
        """
        elements = run_overpass(query)
        added = 0
        for el in elements:
            uid = f"{el['type']}_{el['id']}"
            if uid in seen:
                continue
            tags = el.get("tags", {})
            bounds = el.get("bounds")
            if not bounds:
                continue

            min_x, max_x = round(float(bounds["minlon"]), 6), round(float(bounds["maxlon"]), 6)
            min_y, max_y = round(float(bounds["minlat"]), 6), round(float(bounds["maxlat"]), 6)
            if min_x >= max_x or min_y >= max_y:
                continue

            name = tags.get("name") or f"OSM Protected Area ({province} #{el['id']})"
            if tags.get("boundary") == "national_park" or "milli park" in name.lower():
                dtype = "National Park"
            elif "öçkb" in name.lower() or "özel çevre" in name.lower():
                dtype = "OCKB"
            else:
                dtype = "MPA"

            seen.add(uid)
            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [min_x, min_y], [max_x, min_y], [max_x, max_y], [min_x, max_y], [min_x, min_y]
                    ]],
                },
                "properties": {
                    "osm_id": uid,
                    "mpa_name": name[:140],
                    "designation_type": dtype,
                    "province": province,
                    "data_source": "real",
                },
            })
            added += 1
        print(f"  -> {province}: {added} real protected areas")
        time.sleep(3.0)

    return features


def save_geojson(filename, layer_name, features):
    if features is None:
        return
    if len(features) == 0:
        print(f"[Warning] 0 records fetched for {filename}; existing file was NOT overwritten.")
        return
    path = os.path.join("data", filename)
    geojson = {
        "type": "FeatureCollection",
        "name": layer_name,
        "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
        "features": features,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(features)} real records -> {path}")


def main():
    os.makedirs("data", exist_ok=True)
    fac = fetch_facilities()
    save_geojson("osm_facilities_real.geojson", "osm_facilities_real", fac)

    zones = fetch_coastal_zones()
    save_geojson("osm_coastal_zones_real.geojson", "osm_coastal_zones_real", zones)

    mpas = fetch_protected_areas()
    save_geojson("osm_protected_areas_real.geojson", "osm_protected_areas_real", mpas)

    print("\nFinished checking all 3 real OpenStreetMap layers.")


if __name__ == "__main__":
    main()