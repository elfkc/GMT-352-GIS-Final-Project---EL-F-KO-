import getpass
import json
import os
import random
from datetime import date, timedelta
import psycopg2

random.seed(352)  # Fixed seed for reproducible results

# 9 coastal hubs used as fallback if synthetic top-up rows are needed
HUBS = [
    ("Çeşme", "İzmir", 38.30, 26.32, 0.08),
    ("Foça", "İzmir", 38.67, 26.76, 0.05),
    ("Kuşadası-Selçuk", "İzmir", 37.89, 27.26, 0.06),
    ("Bodrum", "Muğla", 37.05, 27.39, 0.10),
    ("Marmaris-Gökova", "Muğla", 36.93, 28.30, 0.11),
    ("Fethiye-Göcek", "Muğla", 36.66, 29.04, 0.10),
    ("Kaş-Kekova", "Antalya", 36.20, 29.75, 0.12),
    ("Kemer", "Antalya", 36.60, 30.57, 0.07),
    ("Alanya", "Antalya", 36.54, 32.00, 0.07),
]

REAL_MPA_SEEDS = [
    ("Foça Special Environmental Protection Area (ÖÇKB)", "OCKB", 38.68, 26.74),
    ("Karaburun-Ildır Bay ÖÇKB", "OCKB", 38.34, 26.40),
    ("Dilek Peninsula National Park", "National Park", 37.68, 27.15),
    ("Gökova Special Environmental Protection Area (ÖÇKB)", "OCKB", 37.02, 28.28),
    ("Datça-Bozburun ÖÇKB", "OCKB", 36.73, 27.72),
    ("Köyceğiz-Dalyan ÖÇKB", "OCKB", 36.82, 28.63),
    ("Fethiye-Göcek ÖÇKB", "OCKB", 36.69, 28.98),
    ("Patara Special Environmental Protection Area (ÖÇKB)", "OCKB", 36.26, 29.31),
    ("Kaş-Kekova Special Environmental Protection Area (ÖÇKB)", "OCKB", 36.19, 29.78),
    ("Beydağları Coastal National Park (Kemer)", "National Park", 36.58, 30.56),
    ("Belek Special Environmental Protection Area (ÖÇKB)", "OCKB", 36.85, 31.06),
]


def infer_province(lon, lat):
    """Assign province (Izmir, Mugla, Antalya) from geographic coordinates."""
    if lat >= 37.75:
        return "İzmir"
    if lon < 29.22:
        return "Muğla"
    return "Antalya"


def extract_coords(obj, pairs):
    """Recursively collect (lon, lat) pairs from any GeoJSON geometry."""
    if isinstance(obj, list) and len(obj) >= 2 and isinstance(obj[0], (int, float)) and isinstance(obj[1], (int, float)):
        pairs.append((float(obj[0]), float(obj[1])))
    elif isinstance(obj, list):
        for item in obj:
            extract_coords(item, pairs)


def geometry_to_multipolygon(geom, pad_lon=0.010, pad_lat=0.008):
    """Convert any GeoJSON geometry (Point/Line/Polygon) into a valid MultiPolygon WKT and center."""
    pairs = []
    extract_coords(geom.get("coordinates", []), pairs)
    if not pairs:
        return None, None, None

    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0

    # If the geometry is a Point or very small, build a valid coastal bounding box around it
    if (max_x - min_x) < 0.001 or (max_y - min_y) < 0.001:
        min_x, max_x = cx - pad_lon, cx + pad_lon
        min_y, max_y = cy - pad_lat, cy + pad_lat

    wkt = (
        f"MULTIPOLYGON((("
        f"{round(min_x, 6)} {round(min_y, 6)}, "
        f"{round(max_x, 6)} {round(min_y, 6)}, "
        f"{round(max_x, 6)} {round(max_y, 6)}, "
        f"{round(min_x, 6)} {round(max_y, 6)}, "
        f"{round(min_x, 6)} {round(min_y, 6)})))"
    )
    return wkt, round(cx, 6), round(cy, 6)


def make_box_wkt(lon, lat, half_w, half_h):
    """Create a valid counter-clockwise rectangular MultiPolygon WKT."""
    min_x, max_x = round(lon - half_w, 6), round(lon + half_w, 6)
    min_y, max_y = round(lat - half_h, 6), round(lat + half_h, 6)
    return (
        f"MULTIPOLYGON((("
        f"{min_x} {min_y}, {max_x} {min_y}, {max_x} {max_y}, "
        f"{min_x} {max_y}, {min_x} {min_y})))"
    )


def nearest_zone_id(lon, lat, zone_centers):
    """Find the closest coastal management zone for a given point."""
    best_id = zone_centers[0][0]
    best_dist = float("inf")
    for zid, zlon, zlat in zone_centers:
        d = (lon - zlon) ** 2 + (lat - zlat) ** 2
        if d < best_dist:
            best_dist = d
            best_id = zid
    return best_id


def load_geojson_features(filename):
    path = os.path.join("data", filename)
    if not os.path.exists(path):
        print(f"  [Warning] File not found: {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f).get("features", [])


def main():
    print("=== GMT 352 PostGIS Database Loader (Real OSM + Synthetic Top-Up) ===")
    db_host = input("Host [localhost]: ").strip() or "localhost"
    db_port = input("Port [5432]: ").strip() or "5432"
    db_name = input("Database [gmt352_coastal_tourism]: ").strip() or "gmt352_coastal_tourism"
    db_user = input("Username [postgres]: ").strip() or "postgres"
    db_pass = getpass.getpass("PostgreSQL password: ")

    conn = psycopg2.connect(
        host=db_host, port=db_port, dbname=db_name, user=db_user, password=db_pass
    )
    conn.autocommit = False
    cur = conn.cursor()

    try:
        cur.execute("""
            TRUNCATE TABLE
                tourism_activity_log,
                water_quality_log,
                monitoring_station,
                tourism_facility,
                protected_area,
                coastal_zone
            RESTART IDENTITY CASCADE;
        """)

        # ------------------------------------------------------------
        # 1. COASTAL_ZONE (Real OSM bays/capes/beaches + synthetic top-up to >= 210)
        # ------------------------------------------------------------
        zone_centers = []  # (zone_id, lon, lat, zone_name, province, rcc_daily)
        real_zones = 0
        seen_zone_names = set()

        for idx, feat in enumerate(load_geojson_features("osm_coastal_zones_real.geojson"), start=1):
            geom = feat.get("geometry")
            props = feat.get("properties", {})
            if not geom:
                continue
            wkt, cx, cy = geometry_to_multipolygon(geom, pad_lon=0.009, pad_lat=0.007)
            if not wkt:
                continue

            raw_name = props.get("zone_name") or props.get("name") or f"OSM Coastal Zone {idx:03d}"
            zname = raw_name.strip()[:115]
            if zname in seen_zone_names:
                zname = f"{zname[:108]} ({idx})"
            seen_zone_names.add(zname)

            province = props.get("province")
            if province not in ("İzmir", "Muğla", "Antalya"):
                province = infer_province(cx, cy)

            coastline_km = round(random.uniform(1.2, 6.5), 3)
            pcc = random.randint(1200, 6000)
            rcc = int(pcc * random.uniform(0.55, 0.80))

            cur.execute("""
                INSERT INTO coastal_zone
                    (zone_name, province, geom, area_km2, coastline_km, pcc_daily, rcc_daily, status_flag, data_source)
                VALUES
                    (%s, %s, ST_GeomFromText(%s, 4326), 1.0, %s, %s, %s, 'Normal', 'real')
                RETURNING zone_id;
            """, (zname, province, wkt, coastline_km, pcc, rcc))
            zid = cur.fetchone()[0]
            zone_centers.append((zid, cx, cy, zname, province, rcc))
            real_zones += 1

        syn_zones = 0
        while len(zone_centers) < 210:
            syn_zones += 1
            hub_name, province, clat, clon, spread = random.choice(HUBS)
            zlon = clon + random.uniform(-spread, spread)
            zlat = clat + random.uniform(-spread * 0.7, spread * 0.7)
            wkt = make_box_wkt(zlon, zlat, random.uniform(0.008, 0.014), random.uniform(0.006, 0.011))
            coastline_km = round(random.uniform(1.2, 6.5), 3)
            pcc = random.randint(1200, 6000)
            rcc = int(pcc * random.uniform(0.55, 0.80))
            zname = f"{hub_name} Coastal Segment {syn_zones:03d}"

            cur.execute("""
                INSERT INTO coastal_zone
                    (zone_name, province, geom, area_km2, coastline_km, pcc_daily, rcc_daily, status_flag, data_source)
                VALUES
                    (%s, %s, ST_GeomFromText(%s, 4326), 1.0, %s, %s, %s, 'Normal', 'synthetic')
                RETURNING zone_id;
            """, (zname, province, wkt, coastline_km, pcc, rcc))
            zid = cur.fetchone()[0]
            zone_centers.append((zid, zlon, zlat, zname, province, rcc))

        print(f"[1/6] coastal_zone: {real_zones} real + {syn_zones} synthetic = {len(zone_centers)} rows.")

        # ------------------------------------------------------------
        # 2. PROTECTED_AREA (Real OSM + official seeds + synthetic top-up to >= 205)
        # ------------------------------------------------------------
        real_mpas = 0
        seen_mpa_names = set()

        for idx, feat in enumerate(load_geojson_features("osm_protected_areas_real.geojson"), start=1):
            geom = feat.get("geometry")
            props = feat.get("properties", {})
            if not geom:
                continue
            wkt, cx, cy = geometry_to_multipolygon(geom, pad_lon=0.012, pad_lat=0.010)
            if not wkt:
                continue

            raw_name = props.get("mpa_name") or props.get("name") or f"OSM Protected Area {idx:03d}"
            mname = raw_name.strip()[:140]
            if mname in seen_mpa_names:
                mname = f"{mname[:132]} ({idx})"
            seen_mpa_names.add(mname)

            low = mname.lower()
            if props.get("boundary") == "national_park" or "milli park" in low or "national park" in low:
                dtype = "National Park"
            elif "öçkb" in low or "özel çevre" in low:
                dtype = "OCKB"
            else:
                dtype = "MPA"

            cur.execute("""
                INSERT INTO protected_area
                    (mpa_name, designation_type, geom, area_km2, buffer_limit_m, data_source)
                VALUES
                    (%s, %s, ST_GeomFromText(%s, 4326), 1.0, 500, 'real');
            """, (mname, dtype, wkt))
            real_mpas += 1

        for mpa_name, dtype, mlat, mlon in REAL_MPA_SEEDS:
            if mpa_name in seen_mpa_names:
                continue
            wkt = make_box_wkt(mlon, mlat, 0.022, 0.018)
            cur.execute("""
                INSERT INTO protected_area
                    (mpa_name, designation_type, geom, area_km2, buffer_limit_m, data_source)
                VALUES
                    (%s, %s, ST_GeomFromText(%s, 4326), 1.0, 500, 'real');
            """, (mpa_name, dtype, wkt))
            real_mpas += 1

        syn_mpas = 0
        designations = ["OCKB", "MPA", "National Park"]
        while (real_mpas + syn_mpas) < 205:
            syn_mpas += 1
            hub_name, _, clat, clon, spread = random.choice(HUBS)
            mlon = clon + random.uniform(-spread, spread)
            mlat = clat + random.uniform(-spread * 0.7, spread * 0.7)
            wkt = make_box_wkt(mlon, mlat, random.uniform(0.005, 0.011), random.uniform(0.004, 0.009))
            dtype = random.choice(designations)
            mname = f"{hub_name} Sensitive Marine Habitat {syn_mpas:03d}"
            cur.execute("""
                INSERT INTO protected_area
                    (mpa_name, designation_type, geom, area_km2, buffer_limit_m, data_source)
                VALUES
                    (%s, %s, ST_GeomFromText(%s, 4326), 1.0, 500, 'synthetic');
            """, (mname, dtype, wkt))

        print(f"[2/6] protected_area: {real_mpas} real + {syn_mpas} synthetic = {real_mpas + syn_mpas} rows.")

        # ------------------------------------------------------------
        # 3. TOURISM_FACILITY (225 real OSM + 45 synthetic = 270 rows)
        # ------------------------------------------------------------
        zone_coords_only = [(z[0], z[1], z[2]) for z in zone_centers]
        real_fac_count = 0

        for feat in load_geojson_features("osm_facilities_real.geojson"):
            lon, lat = feat["geometry"]["coordinates"]
            props = feat["properties"]
            ftype = props["facility_type"]
            fname = props["facility_name"]
            zid = nearest_zone_id(lon, lat, zone_coords_only)

            if ftype == "hotel":
                cap = random.randint(40, 450)
                emp = random.randint(15, 180)
                rev = round(random.uniform(120000, 1800000), 2)
                bf = random.random() < 0.35
            elif ftype == "marina":
                cap = random.randint(80, 600)
                emp = random.randint(25, 120)
                rev = round(random.uniform(350000, 2500000), 2)
                bf = random.random() < 0.55
            elif ftype == "beach":
                cap = random.randint(150, 1200)
                emp = random.randint(5, 35)
                rev = round(random.uniform(30000, 300000), 2)
                bf = random.random() < 0.65
            else:
                cap = random.randint(15, 60)
                emp = random.randint(4, 18)
                rev = round(random.uniform(40000, 220000), 2)
                bf = False

            cur.execute("""
                INSERT INTO tourism_facility
                    (zone_id, facility_name, facility_type, geom, capacity_beds_or_berths,
                     is_blue_flag, local_employees, seasonal_revenue_usd, data_source)
                VALUES
                    (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326), %s, %s, %s, %s, 'real');
            """, (zid, fname, ftype, lon, lat, cap, bf, emp, rev))
            real_fac_count += 1

        syn_fac_count = 0
        syn_types = ["marina", "beach", "dive_center", "hotel"]
        for i in range(1, 46):
            zid, zlon, zlat, zname, _, _ = random.choice(zone_centers)
            ftype = syn_types[i % len(syn_types)]
            lon = round(zlon + random.uniform(-0.006, 0.006), 6)
            lat = round(zlat + random.uniform(-0.005, 0.005), 6)
            fname = f"{zname[:30]} Eco {ftype.replace('_', ' ').title()} {i:02d}"
            cap = random.randint(30, 400)
            emp = random.randint(8, 95)
            rev = round(random.uniform(60000, 950000), 2)
            bf = ftype in ("beach", "marina") and (random.random() < 0.70)

            cur.execute("""
                INSERT INTO tourism_facility
                    (zone_id, facility_name, facility_type, geom, capacity_beds_or_berths,
                     is_blue_flag, local_employees, seasonal_revenue_usd, data_source)
                VALUES
                    (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326), %s, %s, %s, %s, 'synthetic');
            """, (zid, fname, ftype, lon, lat, cap, bf, emp, rev))
            syn_fac_count += 1

        print(f"[3/6] tourism_facility: {real_fac_count} real + {syn_fac_count} synthetic = {real_fac_count + syn_fac_count} rows.")

        # ------------------------------------------------------------
        # 4. MONITORING_STATION (220 rows)
        # ------------------------------------------------------------
        agencies = [
            "Ministry of Health - Bathing Water Monitoring",
            "Copernicus Marine Service (CMEMS) Grid Point",
            "TURCEV Blue Flag Coastal Station",
        ]
        station_ids = []
        for idx in range(1, 221):
            zid, zlon, zlat, _, province, _ = zone_centers[(idx - 1) % len(zone_centers)]
            slon = round(zlon + random.uniform(-0.005, 0.005), 6)
            slat = round(zlat + random.uniform(-0.004, 0.004), 6)
            pcode = {"İzmir": "IZM", "Muğla": "MGL", "Antalya": "ANT"}[province]
            scode = f"{pcode}-WQ-{idx:03d}"
            agency = random.choice(agencies)

            cur.execute("""
                INSERT INTO monitoring_station
                    (zone_id, station_code, agency_source, geom, is_active, data_source)
                VALUES
                    (%s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326), TRUE, 'synthetic')
                RETURNING station_id;
            """, (zid, scode, agency, slon, slat))
            station_ids.append(cur.fetchone()[0])

        print(f"[4/6] monitoring_station: {len(station_ids)} rows.")

        # ------------------------------------------------------------
        # 5. WATER_QUALITY_LOG (450 rows - Summer 2026: June to September)
        # ------------------------------------------------------------
        start_summer = date(2026, 6, 1)
        for i in range(450):
            sid = station_ids[i % len(station_ids)]
            mdate = start_summer + timedelta(days=random.randint(0, 120))
            is_polluted = random.random() < 0.13

            if is_polluted:
                chl = round(random.uniform(4.5, 12.0), 2)
                turb = round(random.uniform(3.5, 9.5), 2)
                ecoli = random.randint(520, 1400)
                entero = random.randint(210, 650)
            else:
                chl = round(random.uniform(0.3, 3.2), 2)
                turb = round(random.uniform(0.4, 2.8), 2)
                ecoli = random.randint(15, 380)
                entero = random.randint(10, 160)

            cur.execute("""
                INSERT INTO water_quality_log
                    (station_id, measurement_date, chlorophyll_a_ug_l, turbidity_ntu,
                     e_coli_cfu, enterococci_cfu, data_source)
                VALUES
                    (%s, %s, %s, %s, %s, %s, 'synthetic');
            """, (sid, mdate, chl, turb, ecoli, entero))

        print("[5/6] water_quality_log: 450 rows.")

        # ------------------------------------------------------------
        # 6. TOURISM_ACTIVITY_LOG (450 rows - KVKK-compliant daily totals)
        # ------------------------------------------------------------
        for i in range(450):
            zid, _, _, _, _, rcc = zone_centers[i % len(zone_centers)]
            ldate = start_summer + timedelta(days=random.randint(0, 120))
            ratio_target = random.choices(
                [random.uniform(0.35, 0.78), random.uniform(0.81, 0.99), random.uniform(1.02, 1.45)],
                weights=[0.55, 0.25, 0.20]
            )[0]
            visitors = int(rcc * ratio_target)
            boats = random.randint(5, 95)
            waste_ton = round((visitors * random.uniform(0.95, 1.45)) / 1000.0, 3)
            cap_ratio = round(visitors / float(rcc), 3)

            cur.execute("""
                INSERT INTO tourism_activity_log
                    (zone_id, log_date, visitor_count, boat_count, estimated_waste_ton, capacity_ratio, data_source)
                VALUES
                    (%s, %s, %s, %s, %s, %s, 'synthetic');
            """, (zid, ldate, visitors, boats, waste_ton, cap_ratio))

        print("[6/6] tourism_activity_log: 450 rows.")

        # ------------------------------------------------------------
        # 7. DYNAMIC METRIC UTM AREA (NFR-01) AND PSR STATUS UPDATE (FR-06)
        # ------------------------------------------------------------
        cur.execute("""
            UPDATE coastal_zone
            SET area_km2 = ROUND((
                ST_Area(
                    ST_Transform(
                        geom,
                        CASE WHEN ST_X(ST_Centroid(geom)) < 30 THEN 32635 ELSE 32636 END
                    )
                ) / 1000000.0
            )::numeric, 3);
        """)

        cur.execute("""
            UPDATE protected_area
            SET area_km2 = ROUND((
                ST_Area(
                    ST_Transform(
                        geom,
                        CASE WHEN ST_X(ST_Centroid(geom)) < 30 THEN 32635 ELSE 32636 END
                    )
                ) / 1000000.0
            )::numeric, 3);
        """)

        cur.execute("""
            WITH zone_metrics AS (
                SELECT
                    cz.zone_id,
                    COALESCE(MAX(tal.capacity_ratio), 0) AS max_ratio,
                    BOOL_OR(COALESCE(wql.exceeds_threshold, FALSE)) AS has_water_violation
                FROM coastal_zone cz
                LEFT JOIN tourism_activity_log tal ON tal.zone_id = cz.zone_id
                LEFT JOIN monitoring_station ms ON ms.zone_id = cz.zone_id
                LEFT JOIN water_quality_log wql ON wql.station_id = ms.station_id
                GROUP BY cz.zone_id
            )
            UPDATE coastal_zone cz
            SET status_flag = CASE
                WHEN zm.max_ratio > 1.00 OR zm.has_water_violation THEN 'Restricted'
                WHEN zm.max_ratio > 0.80 THEN 'Warning'
                ELSE 'Normal'
            END
            FROM zone_metrics zm
            WHERE cz.zone_id = zm.zone_id;
        """)

        conn.commit()
        print("\nSuccess! All 3 real OSM layers and synthetic top-up records were loaded.")

    except Exception as exc:
        conn.rollback()
        print(f"\n[ERROR] Transaction rolled back: {exc}")
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()