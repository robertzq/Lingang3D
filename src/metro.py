"""Generate Line 16's median and station chainages from the same local OSM extract as terrain.py."""
import json
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon

ROOT = Path(__file__).resolve().parents[1]
ways = {}
stations = {}
for row in (ROOT / "data/features.jsonl").read_text(encoding="utf-8").splitlines():
    kind, osm_id, tags, shape = json.loads(row)
    if kind == "w" and tags.get("railway") == "subway" and tags.get("name") == "上海地铁16号线":
        ways[osm_id] = shape
    if tags.get("station") == "subway" and tags.get("railway") == "station":
        stations[tags["name"]] = Point(shape) if kind == "n" else Polygon(shape).centroid


def median(a, b):
    """Resample at every original vertex, averaging the two one-way tracks."""
    points = set()
    for line in (a, b):
        points.update(line.project(Point(p), normalized=True) for p in line.coords)
    result = []
    for s in sorted(points):
        p = a.interpolate(s, normalized=True)
        q = b.interpolate(s, normalized=True)
        result.append(((p.x + q.x) / 2, (p.y + q.y) / 2))
    return list(LineString(result).simplify(0.00065).coords)


tunnel = median(LineString(ways[245469230]), LineString(ways[460584080][::-1]))
bridge = median(LineString(ways[425957293]), LineString(ways[245469865][::-1]))
assert tunnel[-1] == bridge[0]
route = LineString(tunnel + bridge[1:])
# Trim just inside the western model edge defined in terrain.py.
boundary = LineString([(-13.90, 11.48), (-14.10, 6.9)])
cut = route.project(route.intersection(boundary))
points = [p for p in route.coords if route.project(Point(p)) < cut]
points.append(route.interpolate(cut).coords[0])
line = LineString(points)
names = ("滴水湖", "临港大道", "书院")
stops = [line.project(stations[name]) for name in names]
assert all(line.distance(stations[name]) < 0.020 for name in names)
assert 0 < stops[0] < stops[1] < line.project(Point(tunnel[-1])) < stops[2] < line.length
text = [
    "extends RefCounted",
    "# Generated with src/metro.py from © OpenStreetMap contributors (ODbL).",
    "# East and north in km, measured from Dishui Lake.",
    "const POINTS = [",
    *(f"    Vector2({x:.6f}, {y:.6f})," for x, y in points),
    "]",
    "# 滴水湖、临港大道、书院",
    "const STOPS = [" + ", ".join(f"{v:.6f}" for v in stops) + "]",
    f"const PORTAL = {line.project(Point(tunnel[-1])):.6f}",
]
(ROOT / "godot/art/metro_path.gd").write_text("\n".join(text) + "\n", encoding="utf-8")
print(f"Line 16: {line.length:.3f} km, {len(points)} vertices, stations {stops}")
