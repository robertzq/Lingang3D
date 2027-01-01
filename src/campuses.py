"""Build the school overlay from the same OpenStreetMap extract as the city.

Boundaries are OSM campus outlines, not attendance districts or land records.
Each entry below pairs a closed campus way with its short map label, swatch
and checked name/address. Where a school has several branches, only the named
campus is represented. Coordinates remain in km east/north of Dishui Lake.
"""
import json
import re
from pathlib import Path

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "features.jsonl"
TARGET = ROOT / "godot" / "art" / "campuses.gd"

# Names and campus addresses, checked against university and district listings.
PRIMARY = "https://www.shanghai.gov.cn/pdxqywjy/20260427/7e837b029a3a42e2a3fdc8ec2644990a.html"
SECONDARY = "https://www.pudong.gov.cn/zwgk/ywjy/2025/97/339839.html"
SCHOOLS = {
    # Universities and higher education
    60: (538422237, "上海海事大学", "266ca6",
         "上海海事大学临港校区位于海港大道1550号。校园在大学城南部，北邻上海海洋大学。",
         "https://www.shmtu.edu.cn/12186/list.htm"),
    61: (538422231, "上海海洋大学", "0b939b",
         "上海海洋大学临港校区位于沪城环路999号，北面是上海建桥学院，南面是上海海事大学。",
         "https://zsjy.shou.edu.cn/13863/list.htm"),
    62: (784502662, "上海电力大学", "ba7829",
         "上海电力大学临港校区位于沪城环路1851号，在大学城北部、申港大道北侧。",
         "https://www.shiep.edu.cn/lxfs/list.htm"),
    63: (369444651, "上海电机学院", "6068b5",
         "上海电机学院临港校区位于水华路300号，在大学城西侧，与上海建桥学院相邻。",
         "https://www.sdju.edu.cn/"),
    64: (369444652, "上海建桥学院", "b36167",
         "上海建桥学院位于临港新片区沪城环路1111号。校园北临方竹路，南邻上海海洋大学。",
         "https://gench.edu.cn/2021/0902/c3362a103453/page.htm"),
    65: (1315963906, "中央美院中法学院", "9063b8",
         "中央美术学院（中法）艺术与设计管理学院设在上海校区，位于滴水湖西南侧的环湖南二路1099号。",
         "https://www.cafa.edu.cn/st/2026/80233637.htm"),

    # Schools in the lake-centred view
    66: (1107715744, "上海中学东校高中部", "326ca6",
         "上海中学东校高中部位于橄榄路99号。图中标出的是滴水湖西南侧的高中校园。",
         "https://www.shmeea.edu.cn/download/20260529/7/151078.pdf"),
    67: (1107727397, "华师大附属临港小学", "168a7b",
         "华东师范大学附属浦东临港小学位于云皓路400号，在滴水湖西北侧，靠近临港大道站。",
         "https://www.pudong.gov.cn/zwgk/jyj_lingangxx/2026/56/351610/61b63074c1c2467dbcaf62a9e72d8df5.pdf"),
    68: (1410782499, "上海市滴水湖学校", "9a65ac",
         "上海市滴水湖学校位于环湖东二路99号。校园在滴水湖东北侧，沿环湖道路展开。",
         "https://www.shanghai.gov.cn/pdxqywjy/20250507/4b6f7cccd64a4bc2a7e60cfe5a7d202f.html"),
    69: (444841209, "建平临港小学·古棕", "168a7b",
         "上海市浦东新区建平临港小学古棕校区位于马樱丹路56号，临近海港大道和临港中心。",
         PRIMARY),
    70: (442698027, "明珠临港小学·茉莉", "168a7b",
         "上海市浦东新区明珠临港小学茉莉校区位于茉莉路760号，坐落在申港大道北侧的居住区。",
         PRIMARY),
    71: (1107758502, "建平临港中学", "326ca6",
         "上海市浦东新区建平临港中学位于紫荆花路299号。校园北邻申港大道，向东可到滴水湖。",
         SECONDARY),

    # Additional schools in the wider regional view
    72: (1351219389, "浦东临港科技高中", "326ca6",
         "上海市浦东临港科技高级中学位于银涛路505号，在滴水湖北侧，与中国科学院微小卫星创新研究院相邻。",
         "https://www.shanghai.gov.cn/nw15343/20260602/08fded2f3ed94831bc7781fd2c03f9e2.html"),
    73: (1374908208, "进才书院学校", "9a65ac",
         "上海市浦东新区进才书院学校位于书院镇龙江街1333号，在沙盘北部、轨道交通书院站东北侧。",
         "https://jfy.pudong-edu.sh.cn/web/pdjfy/4560064-4560000019140.htm?Page=2"),
    74: (1365436367, "上海市书院中学", "326ca6",
         "上海市书院中学位于书院镇石皮泐路76号。校园在书院站东南侧、进才书院学校西南侧。",
         "https://www.pudong.gov.cn/zwgk/ywjy/2026/97/354046.html"),
    75: (1365436797, "上海市泥城中学", "326ca6",
         "上海市泥城中学位于泥城镇泥城路6号，靠近大泥公路，南面是沿海产业区。",
         SECONDARY),
    76: (1324389859, "上师大附属秋萍学校", "9a65ac",
         "上海师范大学附属秋萍学校位于芦潮港片区芦云路5号，靠近两港大道。",
         SECONDARY),
    77: (1373237704, "华二临港奉贤分校", "326ca6",
         "华东师范大学第二附属中学临港奉贤分校位于奉贤区正旭南路985号，在临港蓝湾片区。",
         "https://www.fengxian.gov.cn/jiuye/20250929/8d103cbdef4248cb82be985f615a7bea.html"),
}


def campus_outlines():
    """Retain source vertices, sorting each outer ring counterclockwise."""
    wanted = {row[0] for row in SCHOOLS.values()}
    polygons = {}
    with SOURCE.open(encoding="utf8") as fp:
        for line in fp:
            kind, osm_id, tags, points = json.loads(line)
            if kind != "w" or osm_id not in wanted:
                continue
            if tags.get("amenity") not in ("school", "university", "college"):
                raise ValueError(f"Check OSM way {osm_id}: no longer a campus")
            polygon = orient(Polygon(points), sign=1)
            if points[0] != points[-1] or not polygon.is_valid or polygon.area <= 0:
                raise ValueError(f"Invalid campus outline on OSM way {osm_id}")
            polygons[osm_id] = polygon
    if wanted != polygons.keys():
        raise ValueError(f"Missing school ways: {sorted(wanted - polygons.keys())}")
    return polygons


def generate():
    polygons = campus_outlines()
    assert list(SCHOOLS) == list(range(60, 78)) and len(polygons) == len(SCHOOLS)
    rows, outlines = [], []
    for key, (way, title, color, description, source) in SCHOOLS.items():
        assert len(title) <= 11 and len(description) <= 55, title
        assert re.fullmatch("[0-9a-f]{6}", color) and source.startswith("https://")
        site = polygons[way]
        center = site.centroid if site.contains(site.centroid) else site.representative_point()
        x0, y0, x1, y1 = site.bounds
        # Margin for a tilted camera and labels on either side of the site.
        width = max(.78, 1.82 * max(x1-x0, y1-y0))
        row = [title, round(center.x, 5), round(center.y, 5), round(width, 2), color, description]
        rows.append(f"    {key}: " + json.dumps(row, ensure_ascii=False))
        coords = site.exterior.coords[:-1]
        vertices = ", ".join(f"Vector2({x:.5f}, {y:.5f})" for x, y in coords)
        outlines.append(f"    {key}: [{vertices}]")
    text = [
        "extends RefCounted",
        "# Generated by src/campuses.py. Campus outlines © OpenStreetMap contributors (ODbL).",
        "# ID -> [map label, east km, north km, view width km, swatch, description]",
        "const DATA = {", ",\n".join(rows), "}",
        "# Unclosed CCW rings in east/north coordinates. These are not attendance districts.",
        "const SHAPES = {", ",\n".join(outlines), "}", "",
    ]
    TARGET.write_text("\n".join(text), encoding="utf8", newline="\n")
    print(f"Wrote {len(rows)} campuses to {TARGET}")


if __name__ == "__main__":
    generate()
