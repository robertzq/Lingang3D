import osmium as osm, json, math, collections
from pathlib import Path
from shapely.geometry import LineString,Polygon
from shapely import wkb
from shapely.affinity import affine_transform
lon,lat=121.9367,30.8998
def xy(x,y):return (round((x-lon)*95.60,5),round((y-lat)*110.87,5))
def inside(x,y):return 121.665<x<122.01 and 30.81<y<31.025
keys='highway building natural waterway landuse amenity leisure tourism railway aeroway boundary man_made place route public_transport bridge water'.split()
def keep(t):return any(k in t for k in keys)
F=osm.geom.WKBFactory()
fp=open('data/features.jsonl','w',encoding='utf8')
stats=collections.Counter()
def save(k,o,pts):
    t=dict(o.tags)
    stats[k]+=1
    fp.write(json.dumps([k,o.id,t,pts],ensure_ascii=False,separators=(',',':'))+'\n')
class OS(osm.SimpleHandler):
    def node(self,o):
        if o.tags and inside(o.location.lon,o.location.lat) and 'name' in o.tags:
            save('n',o,xy(o.location.lon,o.location.lat))
    def way(self,o):
        if not keep(o.tags):return
        if not any(n.location.valid() and inside(n.lon,n.lat) for n in o.nodes): return
        pts=[xy(n.lon,n.lat) for n in o.nodes if n.location.valid()]
        if len(pts)>1: save('w',o,pts)
    def area(self,o):
        if o.from_way() or not keep(o.tags):return
        if not any(n.location.valid() and inside(n.lon,n.lat) for r in o.outer_rings() for n in r): return
        for r in o.outer_rings():
            save('a',o,[[xy(n.lon,n.lat) for n in ring] for ring in [r]+list(o.inner_rings(r))])
OS().apply_file('data/shanghai.osm.pbf',locations=True)
fp.close()
print(stats)
