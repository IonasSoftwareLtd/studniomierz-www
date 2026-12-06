"""Generuje SVG mapy Polski (województwa) do layouts/_partials/svg/poland-regions.html.

Użycie: python tools/gen_map.py wojewodztwa-min.geojson
Źródło danych: https://github.com/ppatrzyk/polska-geojson
Projekcja musi być zgodna z layouts/_partials/svg/poland-map.html (LON0, LAT0, KX, KY).
"""
import json, sys, math, pathlib

LON0, LAT0 = 14.0, 55.0          # lewy-górny róg
K = 100.0                         # px na stopień szerokości
KX = K * math.cos(math.radians(52))
KY = K

def proj(lon, lat):
    return (lon - LON0) * KX, (LAT0 - lat) * KY

def ring_path(ring):
    pts, last = [], None
    for lon, lat in ring:
        x, y = proj(lon, lat)
        p = (round(x), round(y))
        if last is None or abs(p[0] - last[0]) + abs(p[1] - last[1]) >= 2:
            pts.append(p); last = p
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z"

def slug(s):
    tr = str.maketrans("ąćęłńóśźż", "acelnoszz")
    return s.lower().translate(tr)

data = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
for f in data["features"]:
    g = f["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    d = "".join(ring_path(r) for poly in polys for r in poly)
    name = f["properties"]["nazwa"]
    out.append(f'<path class="map-region map-region--{slug(name)}" data-name="{name}" d="{d}"><title>woj. {name}</title></path>')

target = pathlib.Path(__file__).resolve().parent.parent / "layouts/_partials/svg/poland-regions.html"
target.write_text("{{- /* wygenerowane przez tools/gen_map.py */ -}}\n" + "\n".join(out) + "\n", encoding="utf-8")
print("KX=%.4f KY=%.1f  width=%.1f height=%.1f" % (KX, KY, (24.2 - LON0) * KX, (LAT0 - 49.0) * KY))
