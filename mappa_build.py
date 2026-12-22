"""Genera mappa.js (cartina del sito) da dati geografici pubblici.

Dati (da scaricare in una cartella a parte, NON nel repository):
  Natural Earth 1:10m (pubblico dominio), https://github.com/nvkelso/natural-earth-vector/tree/master/geojson
    ne_10m_admin_0_countries.geojson
  openpolis geojson-italy (CC BY 4.0, dati ISTAT), topojson/limits_IT_regions.topo.json
Uso:  python mappa_build.py <cartella-dati>
"""
import json, sys
from pathlib import Path
from math import cos, radians
from shapely.geometry import shape, box, Polygon, MultiPolygon, LineString, MultiLineString
from shapely.ops import unary_union, transform

QUI = Path(__file__).parent
LON0, LON1, LAT0, LAT1 = 6.2, 19.4, 36.3, 47.1   # area disegnata
K = 100                                          # unita' SVG per grado di latitudine
COS = cos(radians(41.5))
W, H = (LON1 - LON0) * K * COS, (LAT1 - LAT0) * K
AREA = box(LON0 - .5, LAT0 - .5, LON1 + .5, LAT1 + .5)
ITALIA = {"Italy", "San Marino", "Vatican"}


def proietta(g):
    return transform(lambda x, y, z=None: ((x - LON0) * K * COS, (LAT1 - y) * K), g)


def poligoni(g):
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [p for x in getattr(g, "geoms", []) for p in poligoni(x)]


def d_poligoni(g, toll, area_min):
    """Percorso SVG di un'area, semplificata e senza pezzi troppo piccoli."""
    out = []
    for p in poligoni(proietta(g).simplify(toll, preserve_topology=True)):
        if p.area < area_min:
            continue
        for anello in [p.exterior, *p.interiors]:
            c = list(anello.coords)
            if len(c) < 4:
                continue
            out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in c[:-1]) + "Z")
    return "".join(out)


def d_linee(g, toll):
    g = proietta(g).simplify(toll)
    linee = [g] if isinstance(g, LineString) else list(getattr(g, "geoms", []))
    out = []
    for l in linee:
        if isinstance(l, LineString) and l.length > 2:
            out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in l.coords))
    return "".join(out)


def topojson_aree(topo):
    """Decodifica un topojson con quantizzazione (solo quello che serve qui)."""
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    archi = []
    for a in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx; y += dy
            pts.append((x * sx + tx, y * sy + ty))
        archi.append(pts)
    def arco(i):
        return archi[i] if i >= 0 else archi[~i][::-1]
    def anello(idx):
        pts = []
        for i in idx:
            a = arco(i)
            pts.extend(a if not pts else a[1:])
        return pts
    aree = []
    for obj in topo["objects"].values():
        for g in obj["geometries"]:
            if g["type"] == "Polygon":
                aree.append(Polygon(anello(g["arcs"][0]), [anello(r) for r in g["arcs"][1:]]))
            elif g["type"] == "MultiPolygon":
                aree.append(MultiPolygon([Polygon(anello(p[0]), [anello(r) for r in p[1:]]) for p in g["arcs"]]))
    return aree


def main(cartella):
    c = Path(cartella)
    paesi = json.loads((c / "ne_10m_admin_0_countries.geojson").read_text(encoding="utf-8"))["features"]
    ita, est = [], []
    for f in paesi:
        g = shape(f["geometry"])
        if not g.intersects(AREA):
            continue
        g = g.intersection(AREA)
        (ita if f["properties"]["ADMIN"] in ITALIA else est).append(g)
    italia = unary_union(ita)
    # un percorso per paese, cosi' il bordo disegna anche i confini di stato
    esteri = "".join(d_poligoni(g, 0.9, 4) for g in est)
    regioni = topojson_aree(json.loads((c / "limits_IT_regions.topo.json").read_text(encoding="utf-8")))
    confini = unary_union([r.boundary for r in regioni]).intersection(italia.buffer(-0.03))
    dati = {
        "bordi": {"lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1, "k": K, "cos": round(COS, 6)},
        "w": round(W, 1), "h": round(H, 1),
        "italia": d_poligoni(italia, 0.6, 1.5),
        "esteri": esteri,
        "regioni": d_linee(confini, 0.8),
        "mari": [
            {"nome": "Mar Ligure", "lon": 8.45, "lat": 43.45, "r": 0},
            {"nome": "Mar Tirreno", "lon": 12.0, "lat": 39.7, "r": 0},
            {"nome": "Mar Adriatico", "lon": 15.3, "lat": 42.95, "r": 37},
            {"nome": "Mar Ionio", "lon": 18.1, "lat": 38.3, "r": 0},
            {"nome": "Canale di Sicilia", "lon": 13.0, "lat": 36.5, "r": 0},
        ],
        "paesi": [
            {"nome": "Francia", "lon": 6.32, "lat": 44.55, "a": "start"},
            {"nome": "Svizzera", "lon": 8.3, "lat": 46.72, "a": "middle"},
            {"nome": "Austria", "lon": 13.2, "lat": 46.93, "a": "middle"},
            {"nome": "Slovenia", "lon": 14.75, "lat": 46.2, "a": "middle"},
            {"nome": "Croazia", "lon": 15.75, "lat": 45.55, "a": "middle"},
            {"nome": "Bosnia", "lon": 17.7, "lat": 44.3, "a": "middle"},
            {"nome": "Algeria", "lon": 7.3, "lat": 36.5, "a": "middle"},
            {"nome": "Tunisia", "lon": 9.55, "lat": 36.55, "a": "middle"},
        ],
    }
    js = ("// Generato da mappa_build.py. Fonti: Natural Earth (pubblico dominio); confini regionali openpolis/ISTAT (CC BY 4.0).\n"
          "// Disegno indicativo, non per la navigazione.\n"
          f"window.MAPPA = {json.dumps(dati, ensure_ascii=False, separators=(',', ':'))};\n")
    (QUI / "mappa.js").write_text(js, encoding="utf-8")
    print(f"mappa.js: {len(js) // 1024} KB, area {W:.0f} x {H:.0f}")


if __name__ == "__main__":
    main(sys.argv[1])
