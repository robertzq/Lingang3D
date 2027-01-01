"""Lingang / Nanhui. Local tangent plane in km. East +X, north +Y, up +Z."""
from pathlib import Path
import random,collections,json,math,pickle,time,sys
from math import sin,cos,pi,hypot
import numpy as np, mapbox_earcut as ear
import shapely as s
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union as union
from shapely.affinity import translate
R=Path(__file__).resolve().parents[1]
random.seed(620)
rand=random.uniform
pick=random.choice
try:
 import landmarks
 sites=landmarks.SITES
except ImportError:
 sites=[('a',-1.41,1.65,.157),('b',-1.99,-.16,.156),('c',0,0,.033),('d',-.35,-.81,.152),('e',3.106,-1.63,.066),('f',0,1.596,.165),('g',-1.64,-1.85,.185),('h',-1.05,0,.138)]
 landmarks=None
def polys(g):
 if g.is_empty: return
 if g.geom_type=='Polygon':
    if g.area>0.0000002:yield g
 elif hasattr(g,'geoms'):
    for a in g.geoms:yield from polys(a)
def circle(x,y,r,n=32):return Point(x,y).buffer(r,quad_segs=n)
def strip(pts,w):
 return LineString(pts).buffer(w/2,quad_segs=2,join_style=2)
def annulus(r1,r2,a=0,b=360):
 t=np.linspace(math.radians(a),math.radians(b),max(4,int((b-a)/2)+1))
 return Polygon([(r*cos(i),r*sin(i)) for r,ti in [(r2,t),(r1,t[::-1])] for i in ti]).buffer(0)
def fix(p):
 return p if p.is_valid else p.buffer(0)
def P(p):return fix(Polygon(p))
def parse():
 for l in open(R/'data/features.jsonl',encoding='utf8'):
    f,o,t,p=json.loads(l)
    if f=='n':continue
    if f=='a':g=fix(Polygon(p[0],p[1:]))
    elif p[0]==p[-1] and len(p)>3 and not any(k in t for k in ('highway','railway','waterway')):g=P(p)
    else:g=LineString(p)
    if not g.is_empty:yield o,t,g
D=list(parse())
coast={o:list(g.coords) for o,t,g in D if t.get('natural')=='coastline' and g.geom_type=='LineString'}
cline=LineString(sum([coast[i] for i in (365056245,243557490,9976224,845089284,1462523894,842632375)],[])).simplify(.019)
# Soft west and north cut along the urban design study area (diagram p.42), real coast to south and east.
coastpts=[(x,y) for x,y in cline.coords if x>=-19.05 and y<=-1.63 and x<3.44]+[(3.37,-1.37),(3.42,-.89),(3.50,2.29),(.16,10.96)]
print('coast',coastpts[0],coastpts[-1],flush=True)
rim=[(-13.95,11.48),(-14.15,6.9),(-14.48,5.55),(-15.95,2.81),(-16.62,2.11),(-17.4,1.99),(-22.71,2.01),(-22.56,-1.88),(-18.81,-1.91),(-19,-5.85)]
outline=P(coastpts+rim).buffer(.08).buffer(-.08)
print('area',outline.area,outline.bounds)
shore=LineString(coastpts)
# Trace the framework plan, not cadastral boundaries. Plan reference, p.18 / fig. 2-1.
def pp(*pts):
 return P([((x-802)/96,(882-y)/96) for x,y in pts])
ring=annulus(1.348,2.022,-90,318)
ring=ring.difference(annulus(1.29,2.4,-90,-42))
modern=pp((652,400),(690,380),(882,380),(882,598),(1002,598),(1002,709),(1043,790),(942,832),(816,786),(744,714),(718,638),(714,566),(692,550),(692,485),(673,486))
coastal=pp((1043,790),(1082,790),(1082,900),(1106,900),(1106,986),(1088,1030),(1056,1058),(1012,1025),(944,1008),(904,975),(905,846))
innovation=pp((320,796),(404,796),(419,966),(458,1032),(553,1127),(681,1000),(803,1047),(803,1192),(628,1281),(590,1285),(555,1251),(535,1273),(251,986))
culture=pp((381,420),(567,417),(593,517),(637,556),(610,569),(688,650),(705,688),(673,815),(605,785),(505,705),(480,685),(445,681),(389,588),(426,553),(376,505))
civic=pp((404,797),(552,799),(595,809),(664,807),(683,1006),(554,1127),(520,1095),(541,1075),(523,1044),(596,984),(573,963),(535,996),(523,965),(426,965),(405,903))
# Outer clusters, from the action plan and its urban design diagram.
industry=P([(-18.56,-1.9),(-18.57,.46),(-16.62,.46),(-16.37,-.89),(-15.92,-.95),(-15.91,-1.86),(-14.7,-1.92),(-14.25,-.46),(-10.92,-.46),(-10.22,-.59),(-8.93,-1.92),(-8.69,-5.99),(-19,-6)])
port=P([(-9.1,1.2),(-7.4,.28),(-6.48,-.66),(-3.13,-4.28),(-4.7,-5.46),(-5.55,-5.4),(-6.44,-4.56),(-7.8,-4.49),(-7.93,-3.43),(-6.86,-2.11),(-7.95,-1.06),(-9.79,.02)])
mixed=P([(-3.87,4.29),(-3.84,6.8),(-3.56,6.98),(-3.55,9.02),(-2.56,9.34),(-1.68,7.65),(.28,7.65),(.96,5.07),(-1.42,5.07),(-1.88,4.69)])
new=P([(-12.7,10),(-6.56,10.06),(-5.88,9.13),(-5.32,7.54),(-7.98,8.08),(-9.75,8.82),(-12.71,9.06)])
towns=union([P([(-13.9,2.03),(-10.76,1.4),(-9.55,.29),(-10.36,-.16),(-13.86,-.16)]),P([(-12.7,8.5),(-11.25,7.7),(-11.49,6),(-13.1,6.54)]),P([(-9.32,8.1),(-7.55,7.72),(-8.52,6.2),(-9.31,6.65)]),box(-8.65,-4,-7.88,-2.07),box(-20.21,-.84,-18.1,.94)])
zones=[ring,modern,coastal,innovation,culture,civic,industry,port,mixed,new,towns]
# Codes shared with Godot. Roof tints remain muted for legibility.
colors=['#ffb267','#ed8977','#bc91df','#62bebb','#f6c86e','#91b0dc','#829bda','#aa8bd0','#65c6bc','#ecae65','#c1c5b1']
water=[];parks=[];roads=[];routes=collections.defaultdict(list);build=[];canals=[]
for o,t,g in D:
 if not g.intersects(outline) and t.get('name')!='东海大桥':continue
 name=t.get('name','')
 near=g.distance(Point(0,0))<5.5
 if t.get('natural')=='water' and g.area>.0006:
    water.append(g.simplify(.005 if near else .012))
    if name=='滴水湖': lake=g
 if t.get('waterway') in ['canal','river','stream'] and not g.area:
    canals.append(g.simplify(.010).buffer({'river':.036,'canal':.016,'stream':.007}[t['waterway']],quad_segs=2))
 if (t.get('leisure') in ['park','garden'] or t.get('landuse') in ['forest','grass'] or t.get('natural') in ['wood','wetland']) and .003<g.area<5: parks.append(g.simplify(.009))
 if t.get('building') and t.get('building') not in ['roof','no','greenhouse'] and .00019<g.area<.65 and outline.contains(g):build.append((g.simplify(.0026),t))
 h=t.get('highway','')
 if h and g.geom_type=='LineString':
    cls=h.split('_')[0]
    w={'motorway':.036,'trunk':.035,'primary':.030,'secondary':.025,'tertiary':.018,'residential':.012,'unclassified':.013,'service':.007,'pedestrian':.008,'footway':.005}.get(cls,0)
    if (not near and w<.013) or w<.006:continue
    if w<.01 and g.length<.075:continue
    if h.endswith('link'): w*=.57
    if t.get('oneway')=='yes':w*=.70
    if g.distance(Point(0,0))<2.7 and '环湖' in name:w*=1.3
    g=g.simplify(.004 if near else .013)
    path=g.intersection(outline)
    if path.length>.006:roads.append((w,path,name))
    if cls in ['motorway','primary','trunk'] and name in ['沪芦高速','东海大桥','两港大道','环湖西三路','环湖南三路','环湖北三路','临港大道','申港大道']:
        idx=1 if name in ['沪芦高速','东海大桥'] else 2 if '两港' in name else 3
        routes[idx].append(g.intersection(box(-22.2,-9.3,3.6,11.2) if name=='东海大桥' else outline))
 if t.get('railway')=='subway' and ('16' in name or g.distance(Point(0,0))<4.8):
    routes[0].append(g.simplify(.01).intersection(outline))
print('building data',len(build),'roads',len(roads),'water',len(water),'parks',len(parks),flush=True)
water=union(water+canals).intersection(outline).simplify(.004)
dry=outline.difference(water)
green=union(parks+[annulus(1.24,1.35),annulus(2.025,2.283),P([(0,-1.25),(0,-3.1),(1.59,-2.71),(3.29,-1.95),(2.3,-1.39),(1.48,-1.82),(.79,-.98)])]).intersection(dry).simplify(.005)
roadnet=union([g.buffer(w/2,quad_segs=2,join_style=2) for w,g,n in roads]).simplify(.0035)
artery=union([g.buffer(w/2,quad_segs=2,join_style=2) for w,g,n in roads if w>=.019]).simplify(.0035)
print('layers',s.count_coordinates(water),s.count_coordinates(roadnet),flush=True)
# Keep parcels disjoint. Each can be isolated, tinted or returned to model white.
taken=Polygon()
for i,g in enumerate(zones):
 zones[i]=g.intersection(dry).difference(taken)
 taken=union([taken,zones[i]])
for a in zones: s.prepare(a)
def code(x,y):
 for i,a in enumerate(zones):
    if s.contains_xy(a,x,y):return i
 return 11
def col(c):
 return tuple(int(c[i:i+2],16) for i in [1,3,5])
def mix(a,b,k):
 return '#%02x%02x%02x'%tuple(round(x*(1-k)+y*k) for x,y in zip(col(a),col(b)))
B={}
def emit(name,c,verts,faces):
 if len(faces)==0:return
 v,f,cs=B.setdefault(name,([],[],[]));off=len(v)
 v.extend(verts)
 f.extend([tuple(off+int(i) for i in face) for face in faces])
 cs.extend([c]*len(faces))
def plate(name,g,z,c):
 for p in polys(g):
    arr=[np.asarray(r.coords)[:-1] for r in [p.exterior]+list(p.interiors)]
    xy=np.concatenate(arr)
    ends=np.cumsum([len(a) for a in arr],dtype=np.uint32)
    faces=ear.triangulate_float64(xy,ends).reshape(-1,3)
    emit(name,c,[(x,y,z) for x,y in xy.tolist()],faces)
def side(name,g,z0,z1,c):
 for p in polys(g):
    xy=list(s.orient_polygons(p).exterior.coords)[:-1];n=len(xy)
    emit(name,c,[(x,y,z) for z in [z0,z1] for x,y in xy],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
plate('Land',outline,-.0115,'#bbd6b0')
side('Base',outline,-.152,-.0115,'#87a4a1')
plate('Base',outline,-.152,'#729695')
plate('Meadow',dry,-.007,'#c4d5b1')
# Natural lake rim, coastal berms and a low paper-model plinth.
plate('Bank',dry.intersection(water.buffer(.018,quad_segs=1)).simplify(.004),-.005,'#89bd9e')
plate('Water',water,-.009,'#58b9ce')
plate('Park',green,-.001,'#7db589')
plate('SeaEdge',shore.buffer(.029,quad_segs=2),-.002,'#fff0cf')
for i,a in enumerate(zones):
 plate('District_%02d'%i,a,-.0036,colors[i])
 plate('Seam_%02d'%i,a.difference(a.buffer(-(.016 if i<6 else .033),quad_segs=1)).simplify(.003),.0003,mix(colors[i],'#5a4b41',.22))
plate('Street',roadnet,.0008,'#f4f2df')
plate('Avenue',artery,.0016,'#fffdec')
main=union([g.buffer(w*.18,quad_segs=1) for w,g,n in roads if w>.024 or n in ('两港大道','沪芦高速','临港大道','东海大桥')])
plate('Median',main,.0023,'#a9b6b8')
for i,lines in routes.items():
 g=union([a.buffer([.041,.046,.042,.030][i],quad_segs=2) for a in lines]).simplify(.006)
 plate('Route%d'%i,g,.016-i*.001,['#038c91','#ee6b39','#9e61c6','#c99b32'][i])
 if i==1:
    deck=g.difference(outline.buffer(-.01))
    plate('Bridge',deck,.011,'#f8eacb');side('Bridge',deck,-.008,.011,'#638486')
    plate('BridgeStripe',deck.buffer(-.018),.012,'#aebabb')
for x,y in [(-1.06,1.07),(-2.88,2.89),(-8.65,6.845)]:
 plate('Route0',circle(x,y,.115,10),.019,'#03515a')
 plate('Route0',circle(x,y,.080,10),.021,'#fffcf1')
# Port piers and civic facilities.
pier=union([box(-10.27,-7.05,-10.21,-5.94),box(-11.04,-7.17,-9.48,-7.02)])
plate('Pier',pier,.008,'#e8e1c7');side('Pier',pier,-.020,.008,'#8faaaa')
# Schematic coastal development corridor and bridge links to the islands.
belt=LineString([(-21,-3.15),(-14,-3.21),(-9,-3.28),(-6.86,-3.11),(-5.36,-2.74),(-3.8,-1.95),(-2.82,-1.15),(-2.41,-.52),(-2.31,.43),(-2.03,1.37),(-1.48,2.27),(-1.1,3.42),(-1.13,4.8),(-1.32,6.1),(-1.87,7.67),(-2.81,9.8)])
for i in np.arange(0,belt.length-.32,.42):
 a=belt.interpolate(i);b=belt.interpolate(i+.28)
 plate('Corridor',strip([a,b],.136),.13,'#12616e')
for pts in [[(-1.37,0),(-1.154,0)], [(-.95,-.97),(-.72,-.747),(-.50,-.774)], [(0,1.39),(0,1.15),(.099,.951)]]:
 deck=strip(pts,.032)
 plate('Footbridge',deck,.004,'#f8f4d5')
 side('Footbridge',deck,-.01,.004,'#9eaaac')
print('ground mesh',sum(len(v[1]) for v in B.values()),flush=True)


# White model volumes. Preserve mapped outlines, interpolate unrecorded massing only in urban blocks.
clear=union([circle(x,y,r,12) for nm,x,y,r in sites])
s.prepare(clear)
def rect(x,y,w,d,a):
 u=cos(a)*w*.5; v=sin(a)*w*.5
 m=-sin(a)*d*.5; n=cos(a)*d*.5
 return Polygon([(x+i*u+j*m,y+i*v+j*n) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def block(g,h,k,is_ind=False,kind='City',z=.001,force=None):
 if g.is_empty:return
 roof=force or pick(['#fffaf0','#fdfbf3','#f2f3eb','#fbf6e9']) if not is_ind else pick(['#e6f0ef','#e0e9ee','#f0f1eb','#b8d6df'])
 face=mix('#adc5cd',colors[k] if k<11 else '#a5b8ad',.28 if k<6 else .1)
 if h>.113:face=pick(['#78adc2','#84afc0','#9cbbc6','#8fbccd'])
 tag='%s_%02d'%(kind,k)
 plate(tag,g,h,roof)
 side(tag,g,z,h,face)
 if h>.135 and g.area>.001:
    top=g.buffer(-.008,quad_segs=1,join_style=2)
    side(tag,top,h,h+.010,'#98b9c3');plate(tag,top,h+.010,'#e1eaec')
def height(x,y,k,area,t):
 if t.get('height','').replace('.','',1).isdigit():
    return max(.012,min(.55,float(t['height'])*.0019))
 if t.get('building:levels','').isdigit():return min(.41,max(.016,int(t['building:levels'])*.006))
 if area>.014:return rand(.021,.042)
 if k in [6,7,8,9] or t.get('building') in ['industrial','warehouse','house']:return rand(.018,.045)
 if k==0 or k==1 and y<2.1:return rand(.068,.193)
 if k in [4,5,10] or t.get('building')=='apartments':return rand(.042,.101)
 return rand(.025,.067)
occupied=[]
for geom,t in build:
 if clear.intersects(geom):continue
 for g in polys(geom):
    if g.area<.00022 or g.area>.29:continue
    x,y=g.centroid.coords[0];k=code(x,y)
    if g.distance(Point(0,0))<1.23 or k==11 and g.area<.00067:continue
    h=height(x,y,k,g.area,t)
    block(g,h,k,g.area>.012 or k in (6,7,8,9))
    occupied.append(g)
print('OSM modeled',len(occupied),flush=True)
# A disjoint placement mask for supplementary volumes. Maps to the principal axes of each district.
rail_clear=union([union(routes[0]).buffer(.046),*[circle(x,y,.116) for x,y in [(-1.06,1.07),(-2.88,2.89),(-8.65,6.845)]]])
no_build=union([clear,water,green,roadnet,rail_clear,*occupied]).buffer(.006,quad_segs=1)
s.prepare(no_build)
filled=[]
def supplement(x,y,w,d,a,k,h,ind=False):
 if not s.contains_xy(zones[k],x,y):return
 shape=rect(x,y,w,d,a)
 if no_build.intersects(shape) or not zones[k].contains(shape):return
 filled.append(shape)
 block(shape,h,k,ind,'Mass')
# Blocks along the arcs are aligned with Dishui Lake, with lower southern and eastern densities.
for r,w,d,cnt in [(1.433,.059,.053,96),(1.554,.050,.064,103),(1.668,.066,.060,103),(1.854,.052,.075,115),(1.944,.063,.049,125)]:
 for i in range(cnt):
    t=(i+.5)*2*pi/cnt; x,y=r*cos(t),r*sin(t)
    if x>.18 and y<.8 and random.random()<.56:continue
    h=rand(.045,.113)+max(0,y*.058)*rand(.1,1.86)
    supplement(x,y,w*rand(.7,1.2),d,t+pi/2,0,h)
for k,dx,dy,a in [(1,.119,.105,0),(2,.126,.112,.04),(3,.125,.115,.73),(4,.113,.098,.79),(5,.103,.094,0),(6,.275,.242,-.05),(7,.196,.139,-.77),(8,.25,.213,.03),(9,.245,.194,-.04),(10,.181,.155,.02)]:
 x0,y0,x1,y1=zones[k].bounds;cx=(x0+x1)/2;cy=(y0+y1)/2;span=hypot(x1-x0,y1-y0)*.51
 for i in np.arange(-span,span,dx):
    for j in np.arange(-span,span,dy):
        x=cx+i*cos(a)-j*sin(a);y=cy+i*sin(a)+j*cos(a)
        if not s.contains_xy(zones[k],x,y):continue
        if random.random()<(.46 if (k in [1,2] and (x>1 or y>3)) else .12):continue
        if k in (6,7,8,9):
            supplement(x,y,dx*rand(.48,.78),dy*rand(.36,.76),a,k,rand(.022,.055),True)
        else:
            supplement(x,y,dx*rand(.36,.65),dy*rand(.21,.45),a,k,rand(.042,.161) if k!=3 or x>-2 else rand(.026,.052))
print('infill',len(filled),flush=True)
# Additional visual cues: sailing boats, light towers, harbour gantries and berth at the bay.
for i in range(10):
 x=-10.92+i*.145;y=-7.105
 for dx in [-.027,.027]:
    block(rect(x+dx,y,.017,.08,0),.088,11,kind='Port',z=.008,force='#efa070')
 block(rect(x,y-.04,.084,.015,0),.102,11,kind='Port',z=.086,force='#e97942')
 block(rect(x,y-.06,.013,.18,0),.119,11,kind='Port',z=.10,force='#e48b55')
for x,y,a in [(.48,-.54,.7),(.68,-.49,.25),(.39,-.68,.8),(-.58,.5,-.41),(5.1,.81,2.5),(.3,-5.4,-.89),(-5.4,-6.9,-1.21)]:
 u=.009 if hypot(x,y)<2 else .022
 def boat(dx,dy,h):return x+(dx*cos(a)-dy*sin(a))*u,y+(dx*sin(a)+dy*cos(a))*u,h*u-.008
 emit('Sail','#fff8df',[boat(i,j,0.3) for i,j in [(-1,-1.8),(1,-1.8),(1,1),(0,2.5),(-1,1)]],[(0,1,2,3,4)])
 emit('Sail','#fff8df',[boat(*p) for p in [(0,0,.38),(0,0,4.7),(.57,-2,.6)]],[(0,1,2)])
 emit('Sail','#f39a52',[boat(*p) for p in [(0,.2,.55),(0,.2,4.5),(.23,2,.7)]],[(0,1,2)])
# Stylized green canopies. Small groups follow parks, the lakefront walk and canal banks.
free=union([no_build.difference(green),*filled,clear,roadnet,water])
s.prepare(free);s.prepare(dry);s.prepare(green)
trees=0
def tree(x,y,r):
 global trees
 if not s.contains_xy(dry,x,y) or s.contains_xy(free,x,y):return
 a=rand(0,pi);h=rand(1.14,1.91)*r
 xy=[(x+r*cos(a+i*2*pi/5),y+r*sin(a+i*2*pi/5),h*.42) for i in range(5)]
 col=pick(['#368965','#469c78','#64b27d','#78b975','#418e74','#629e64'])
 emit('Grove',col,xy+[(x,y,h),(x,y,-.001)],[(i,(i+1)%5,5) for i in range(5)]+[((i+1)%5,i,6) for i in range(5)])
 trees+=1
for r in [1.307,1.332,2.048,2.168,2.217]:
 for a in np.arange(0,2*pi,rand(.013,.026)):
    tree(r*cos(a)+rand(-.011,.011),r*sin(a)+rand(-.011,.011),rand(.011,.023))
for i in range(6000):
 x=rand(-5.6,3.5);y=rand(-4.2,5.7)
 if s.contains_xy(green,x,y) or random.random()<.074:
    for j in range(3):tree(x+rand(-.05,.05),y+rand(-.05,.05),rand(.012,.031))
for i in range(450):
 x=rand(-20.5,.8);y=rand(-5.55,10.6)
 if code(x,y)==11 and hypot(x,y)>5.3:
    for j in range(3):tree(x+rand(-.07,.07),y+rand(-.07,.07),rand(.025,.056))
print('trees',trees,flush=True)
for j,(nm,x,y,r) in enumerate(sites):
 if j!=2:
    deck=circle(x,y,r*.91,16)
    if j in [3,7]:
        plate('Islands',deck,-.0008,'#9bcb98')
        side('Islands',deck,-.011,-.0008,'#83a59a')
    else:plate('CivicPlaza',deck,-.0001,'#f3e8cf')
if landmarks:
 landmarks.build(lambda k,c,v,f:emit('Icon'+str([a[0] for a in sites].index(k)) if k in [a[0] for a in sites] else 'Icons',c,v,f))
# Physical road lamps on the lakefront and bridge. One buffer of luminous anchors.
lamps=[]; lampmask=set()
def bulb(x,y,z,kind):
 key=(round(x*44),round(y*44))
 if key in lampmask:return
 lampmask.add(key)
 lamps.append([round(x,5),round(-y,5),z,kind])
 if kind in (1,2):
    base=.012 if kind==2 else .001
    r=.00093
    emit('Lamps','#607782',[(x+i*r,y+j*r,h) for h in (base,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
for i in range(220):
 t=2*pi*i/220
 x,y=1.288*cos(t),1.288*sin(t)
 if dry.contains(Point(x,y)):bulb(x,y,.014,1)
for o,t,g in D:
 if not isinstance(g,LineString):continue
 n=t.get('name','');h=t.get('highway','')
 ringroad=n.startswith('环湖') and n.endswith('路')
 if not h or not (ringroad or h in ['motorway','trunk','primary','secondary']):continue
 bridge=n=='东海大桥' and g.length>5
 if bridge:
    g=g.intersection(box(-5,-9.29,3,-4.51))
    if g.is_empty or not isinstance(g,LineString):continue
 step=.068 if bridge else .054 if ringroad else .085 if h!='secondary' else .147
 for i,d in enumerate(np.arange(step*.35,g.length,step)):
    a=g.interpolate(d);b=g.interpolate(d+.009)
    if not bridge and not outline.contains(a):continue
    theta=math.atan2(b.y-a.y,b.x-a.x)
    shift=.033 if bridge else (.009 if t.get('oneway')=='yes' else .014)
    x,y=a.x+sin(theta)*shift,a.y-cos(theta)*shift
    if bridge and i%2==0 and a.y<-4.74:
        p=rect(a.x,a.y,.016,.021,theta)
        side('Pylons',p,-.12,-.007,'#9daab0')
        p=rect(a.x,a.y,.027,.052,theta)
        side('Pylons',p,-.025,.0001,'#8797a0')
    bulb(x,y,.036 if bridge else .022 if ringroad else .015,2 if bridge else 1 if ringroad else 0)
print('lamp anchors',len(lamps))
with open(R/'godot/art/lamps.dat','wb') as f: f.write(np.array(lamps,dtype='<f4').tobytes())
print('objects',len(B),'vertices',sum(len(v[0]) for v in B.values()),'faces',sum(len(v[1]) for v in B.values()))
with open(R/'data/meshes.pickle','wb') as f:
 pickle.dump({name:([tuple(map(float,i)) for i in v],fcs,c) for name,(v,fcs,c) in B.items()},f,protocol=4)
json.dump({'site':sites,'footprints':len(occupied),'infill':len(filled),'trees':trees,'area':outline.area,'mesh':{k:len(f) for k,(v,f,c) in B.items()}},open(R/'checks/model.json','w',encoding='utf8'),ensure_ascii=False,indent=1)


