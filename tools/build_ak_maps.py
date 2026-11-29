"""Builds the maps for Aardrijkskunde (world + Europe) from Natural Earth (public domain).

Usage: python3 tools/build_ak_maps.py ne_50m_admin_0_map_subunits.geojson
Writes app/static/aardrijkskunde/wereld.json and europa.json: {w, h, land, places: {key: [x, y]}}.
Place names and groups live in app/modules/aardrijkskunde/content.py (KAART); only coordinates are here.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_map import clip, dp  # noqa: E402

# key -> (lon, lat)
WORLD_PLACES = {
    "stille": (-150, 8), "atlantische": (-35, 20), "indische": (80, -12), "zuidelijke": (20, -61), "ijszee": (35, 75),
    "g-noord-atl": (-45, 30), "g-zuid-atl": (-15, -27), "g-noord-pac": (-150, 32), "g-zuid-pac": (-110, -32),
    "g-ind": (75, -32),
    "peru": (-76, -10), "australie": (134, -25), "marianen": (147, 15), "golf-mexico": (-90, 25),
    "fukushima": (141, 37.4), "hawaii": (-157, 20), "mid-atl-rug": (-28, -10), "ijsland": (-19, 65),
    "middellandse": (18, 35), "noordzee-w": (3, 56),
}
EUROPE_PLACES = {
    "noordzee": (3, 56), "waddenzee": (5.4, 53.42), "kanaal": (-1.5, 50.1), "middellandse": (5, 38.5), "zwarte": (34, 43.3),
    "kaspische": (51, 42), "atlantisch": (-18, 48), "ijszee-e": (42, 73.5),
    "alpen": (10.5, 46.6), "oeral": (59.5, 61), "oeralrivier": (53, 49.5), "kaukasus": (44, 42.9), "balkan": (21.5, 42.5),
    "scandinavie": (15, 64), "iberie": (-4, 40), "pyreneeen": (0.5, 42.7),
}


def equal_earth(lon, lat):
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    m = math.sqrt(3) / 2
    lam, phi = math.radians(lon), math.radians(lat)
    th = math.asin(m * math.sin(phi))
    t2 = th * th
    t6 = t2 ** 3
    x = lam * math.cos(th) / (m * (a1 + 3 * a2 * t2 + t6 * (7 * a3 + 9 * a4 * t2)))
    y = th * (a1 + a2 * t2 + t6 * (a3 + a4 * t2))
    return x, -y


def laea(lon0, lat0):
    l0, p0 = math.radians(lon0), math.radians(lat0)
    def f(lon, lat):
        lam, phi = math.radians(lon), math.radians(lat)
        k = math.sqrt(2 / (1 + math.sin(p0) * math.sin(phi) + math.cos(p0) * math.cos(phi) * math.cos(lam - l0)))
        return k * math.cos(phi) * math.sin(lam - l0), -k * (math.cos(p0) * math.sin(phi) - math.sin(p0) * math.cos(phi) * math.cos(lam - l0))
    return f


def build(feats, proj, corners, width, places, eps, keep, out, lon_ok):
    xs, ys = zip(*(proj(lo, la) for lo, la in corners))
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = width / (x1 - x0)
    h = round((y1 - y0) * s)
    tr = lambda lo, la: ((proj(lo, la)[0] - x0) * s, (proj(lo, la)[1] - y0) * s)  # noqa: E731
    rings = []
    for f in feats:
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            ring = poly[0]
            if not any(lon_ok(lo, la) for lo, la in ring):
                continue
            pr = clip([tr(lo, la) for lo, la in ring], 0, 0, width, h)
            if len(pr) < 3:
                continue
            pr = dp(pr + [pr[0]], eps)[:-1]
            if len(pr) >= 3 and abs(sum(pr[i - 1][0] * pr[i][1] - pr[i][0] * pr[i - 1][1] for i in range(len(pr)))) / 2 > keep:
                rings.append(pr)
    d = "".join("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in r) + "Z" for r in rings)
    data = {"w": width, "h": h, "land": d, "places": {k: [round(v, 1) for v in tr(lo, la)] for k, (lo, la) in places.items()}}
    json.dump(data, open(out, "w"), separators=(",", ":"))
    print(out, width, "x", h, len(json.dumps(data)) // 1024, "KB")


def main(path):
    feats = json.load(open(path))["features"]
    os.makedirs("app/static/aardrijkskunde", exist_ok=True)
    build(feats, equal_earth, [(-180, 0), (180, 0), (0, 84), (0, -72)], 1000, WORLD_PLACES, 0.7, 4,
          "app/static/aardrijkskunde/wereld.json", lambda lo, la: la > -72 or True)
    eu = laea(22, 54)
    corners = [(-26, 64), (-12, 36), (68, 64), (55, 38), (30, 76), (5, 34)]
    build(feats, eu, corners, 1000, EUROPE_PLACES, 0.5, 2, "app/static/aardrijkskunde/europa.json",
          lambda lo, la: -40 < lo < 90 and 25 < la < 84)


if __name__ == "__main__":
    main(sys.argv[1])
