"""Hand-built model-scale silhouettes of Lingang landmarks.

SITES uses kilometres east and north of the Dishui Lake sculpture. Local
dimensions below are in metres. The city-wide vertical exaggeration is applied
only on export. Geometry is schematic, with thicker ribs for small web views.
"""
from math import cos, sin, pi, hypot, tau


SITES = [
    ("上海天文馆", -1.41, 1.65, .157),
    ("中国航海博物馆", -1.99, -.16, .156),
    ("滴水湖湖心雕塑", 0, 0, .033),
    ("上海滴水湖洲际酒店", -.35, -.81, .152),
    ("南汇嘴司南鱼", 3.106, -1.63, .066),
    ("金融湾荣耀之环", 0, 1.596, .165),
    ("临港中心", -1.64, -1.85, .185),
    ("中银西岛金融中心", -1.05, 0, .138),
]
IVORY = "#fff9eb"
PEARL = "#dce9e7"
GLASS = "#81bcc9"
TEAL = "#467b91"
SLATE = "#2d5268"
COPPER = "#d58c55"


def _rotate(x, y, a):
    return x*cos(a) - y*sin(a), x*sin(a) + y*cos(a)


def _rect(x, y, w, d, a=0):
    return [(x + u, y + v) for i, j in [(-1,-1), (1,-1), (1,1), (-1,1)]
            for u, v in [_rotate(i*w/2, j*d/2, a)]]


def _cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0])


def _unit(v):
    length = hypot(*v)
    return tuple(k / length for k in v)


class _Model:
    """Batch triangles by landmark and paint. All winding here is CCW."""

    def __init__(self):
        self.parts = {}
        self.z0 = 0

    def mesh(self, paint, points, faces):
        verts, tris = self.parts.setdefault(paint, ([], []))
        off = len(verts)
        verts.extend(points)
        tris.extend((off + a, off + b, off + c) for a, b, c in faces)

    def loft(self, paint, rows, close=True, caps=False):
        """Join matching rows. Rows with a single point are fan centres."""
        points, faces = [], []
        prev = None
        for row in rows:
            cur = list(range(len(points), len(points) + len(row)))
            points.extend(row)
            if prev:
                n = max(len(prev), len(cur))
                for i in range(n if close else n-1):
                    j = (i+1) % n
                    a, b = prev[i % len(prev)], prev[j % len(prev)]
                    c, d = cur[j % len(cur)], cur[i % len(cur)]
                    if a != b:
                        faces.append((a, b, c))
                    if c != d:
                        faces.append((a, c, d))
            elif caps:
                faces.extend((cur[0], cur[i+1], cur[i]) for i in range(1, len(cur)-1))
            prev = cur
        if caps:
            faces.extend((cur[0], cur[i], cur[i+1]) for i in range(1, len(cur)-1))
        self.mesh(paint, points, faces)

    def slab(self, paint, outline, z, h):
        self.loft(paint, [[(x, y, zz) for x, y in outline] for zz in (z,z+h)], caps=True)

    def box(self, paint, x, y, w, d, z, h, a=0):
        self.slab(paint, _rect(x, y, w, d, a), z, h)

    def lathe(self, paint, x, y, profile, n=20):
        self.loft(paint, [[(x + r*cos(i*tau/n), y + r*sin(i*tau/n), z)
                           for i in range(n if r else 1)] for r, z in profile])

    def ring(self, paint, x, y, r, width, z, h, n=24):
        self.lathe(paint, x, y, [(r-width,z), (r,z), (r,z+h), (r-width,z+h),
                                 (r-width,z)], n)

    def tube(self, paint, path, radius, axis=(0,0,1), sides=4):
        """Parallel frames around a narrow structural member."""
        rows = []
        loop = all(abs(a-b)<1e-6 for a,b in zip(path[0],path[-1]))
        for i, p in enumerate(path):
            start, end = path[max(i-1,0)], path[min(i+1,len(path)-1)]
            if loop and (i == 0 or i == len(path)-1):
                start,end = path[-2],path[1]
            tangent = _unit(tuple(v-u for v,u in zip(end,start)))
            normal = _unit(_cross(tangent, axis))
            up = _cross(tangent, normal)
            rows.append([tuple(p[k] + radius * (cos(tau*j/sides)*normal[k] +
                         sin(tau*j/sides)*up[k]) for k in range(3)) for j in range(sides)])
        self.loft(paint, rows, caps=not loop)

    def export(self, emit, site):
        name, cx, cy, _ = site
        for paint, (points, faces) in self.parts.items():
            emit(name, paint, [(cx + x*.001, cy + y*.001, self.z0 + z*.0019)
                               for x,y,z in points], faces)


def _astronomy(m):
    # The main ribbon circles the inverted atrium, then curls south.
    def orbit(z, k):
        return [(-2 + k*51*cos(t), -19 + k*66*sin(t), z + 3*sin(t))
                for t in (tau*i/32 for i in range(32))]
    m.loft(SLATE, [orbit(3,.87), orbit(7,.90)], caps=True)
    m.lathe(SLATE, -2, -19, [(0,0),(42,0),(43,6),(0,6)])
    m.loft(GLASS, [orbit(6,.9), orbit(15,.96)])
    m.loft(IVORY, [orbit(14,.96), orbit(18,1), orbit(19,1),
                   [(-1 + 24*cos(tau*i/32), 7 + 24*sin(tau*i/32), 24)
                    for i in range(32)]])
    m.lathe(PEARL, -1, 7, [(25,22),(34,25),(33,28),(21,28),(21,25)], 32)
    m.lathe(TEAL, -1, 7, [(21,25),(21,27),(18,24),(14,22),(0,21)], 32)
    m.lathe(GLASS, -1, 7, [(13,22.4),(9,21.9),(5,21.5),(0,21.5)], 24)
    m.ring(COPPER,-1,7,21.5,1.3,27,1.5)

    # South-facing blue sphere set into a circular roof recess.
    m.lathe(IVORY, 5,-64, [(0,0),(23,0),(27,13),(28,16),(19,18),(0,18)])
    m.ring(SLATE, 5,-64, 20,4.5,17,1.7)
    m.lathe(GLASS, 5,-64, [(16,17.5),(16,20),(15,23),(13,26),
                            (10,29),(6,30.5),(0,31.5)], 20)
    # A daylight hole pierces the overhanging west canopy.
    def canopy(rx, ry, x, y, z):
        return [(x+rx*cos(i*tau/28), y+ry*sin(i*tau/28), z+ry*sin(i*tau/28)*.065)
                for i in range(28)]
    m.loft(IVORY, [canopy(8,8,-63,-35,15), canopy(36,45,-43,-17,15),
                    canopy(38,46,-43,-17,18), canopy(8,8,-63,-35,18),
                    canopy(8,8,-63,-35,15)])
    m.ring(COPPER,-63,-35,9,1.4,17,1.8,16)
    ramp = []
    for i in range(27):
        a = .35+i*.2
        r = 32+i*.48
        ramp.append((-1+r*cos(a), 7+r*sin(a), 28-i*.266))
    m.tube(PEARL, ramp, 2.25)
    m.tube(TEAL, [(x,y,z-1.55) for x,y,z in ramp], 2.45)
    for x, y, r, h in [(64,73,12,19),(56,45,6,12)]:
        m.lathe(PEARL,x,y,[(0,0),(r,0),(r,h),(0,h)],14)
        m.lathe(TEAL,x,y,[(r,h),(r*.85,h+r*.45),(r*.6,h+r*.72),(0,h+r*.86)],14)


def _maritime(m):
    # Two bowed shells, overlapping above the centre, form the sail hall.
    m.box(SLATE,-15,-12,162,161,0,6)
    m.box(PEARL,-15,-12,166,165,5.8,2)
    m.box(TEAL,-15,-13,99,105,7.7,4)
    for side in (-1,1):
        x = -15 + side*67
        m.box(GLASS,x,-12,29,124,7.7,13)
        m.box(IVORY,x,-12,31,127,20.5,2.5)
        m.box(TEAL,x,-12,19,109,22.9,1.1)
        for y in (-76,52):
            for j in (-1,0,1):
                m.box(IVORY,x+j*13,y,1.8,2.5,8,13)
        for j in range(10):
            m.box(PEARL,x+14*side,-72+j*13.3,2.8,2,7.8,13)
        def sail(t, u):
            # u follows the curved edge from front to back, t rises to the tip.
            bow = 1-u*u
            x0 = 13 + 12*bow + 8*sin(t*pi) - 26*t*t
            y0 = u*(37-16*t) + side*10*t
            z0 = 11 + t*(29+19*bow+8*side*u)
            return (-15+side*x0,-18+y0,z0)
        m.loft(IVORY if side>0 else PEARL, [[sail(i/10,side*(j/7-1))
                for j in range(15)] for i in range(11)], close=False)
        m.tube(IVORY,[sail(1,j/7-1) for j in range(15)],1.4)
        for u in (-1,1):
            m.tube(PEARL,[sail(i/10,u) for i in range(11)],1,axis=(0,1,0))
    # Glazed end walls follow both of the curving shell edges.
    for u in (-1,1):
        rows = []
        for i in range(7):
            t = i/10
            row = []
            for k in range(-4,5):
                s = -k*u/4
                row.append((-15+s*(13+8*sin(t*pi)-26*t*t),
                            -18+u*(37-16*t+5*(1-s*s))+s*10*t,
                            11+t*(29+8*s*u+8*(1-s*s))))
            rows.append(row)
        m.loft(GLASS,rows,close=False)
    for j in range(6):
        m.box(IVORY,-15,89-j*4,60,4.2,0,1.4+j*1.2)


def _drop(m):
    # The concrete float rests on the lake. The eight loops share their poles.
    m.z0 = -.010
    m.lathe(SLATE,0,0,[(0,0),(15,0),(15,.85),(0,.85)],24)
    m.lathe(PEARL,0,0,[(0,.85),(14.8,.85),(14.8,1.3),(0,1.3)],24)
    m.ring(COPPER,0,0,12.7,.95,1.2,.4)
    m.lathe(GLASS,0,0,[(4,1.3),(3.5,2.9),(2.5,3.7),(0,4.3)],16)
    for k in range(8):
        a = -.58+k*.15
        path = [(cos(a)*10.7*cos(t),sin(a)*10.7*cos(t),12.8+9.13*sin(t))
                for t in [tau*j/22 for j in range(23)]]
        m.tube((PEARL,IVORY,GLASS,IVORY)[k%4],path,1.02,(-sin(a),cos(a),0))


def _hotel(m):
    # Five gently pointed wings with continuous white terrace bands.
    for i in range(5):
        a = 1.42+i*tau/5
        def petal(length,width,z):
            points = []
            for j in range(16):
                t = j*tau/16
                u = 66+length*cos(t)
                v = width*sin(t)*(.69+.31*abs(sin(t))) + .1*(u-66)
                x,y = _rotate(u,v,a)
                points.append((x+8,y+16,z))
            return points
        m.loft(TEAL,[petal(57,20,0),petal(57,20,17)],caps=True)
        for z in (3.5,8,12.5):
            m.loft(PEARL,[petal(57,20,z),petal(59,23,z+.1),
                          petal(59,23,z+1.2),petal(57,20,z+1.3)])
        m.loft(IVORY,[petal(57,20,16.5),petal(59,23,17),petal(59,23,18.7),
                      petal(38,7,20.5)])
        m.loft(GLASS,[petal(38,7,20.5),petal(30,4,21.7)],caps=True)
    m.lathe(IVORY,8,16,[(0,0),(20,0),(20,19),(23,21),(15,22)],20)
    m.lathe(GLASS,8,16,[(15,22),(10,24),(0,24.8)],20)
    m.ring(COPPER,8,16,17,1.8,21.8,1.3)


def _fish(m):
    # Reduced steel diagrid. The head rises at the south end of the pavilion.
    m.lathe(PEARL,0,0,[(0,0),(39,0),(37,1.2),(0,1.2)],24)
    m.ring(COPPER,0,0,32,1.6,1.18,.36)
    def rib(t,u):
        x = (4+9*t-2*sin(t*tau))*sin(u)
        y = 27-54*t + cos(u)*8*(.5-t)
        z = 1.5 + (4+13*t*t+5*(1-t)**4)*(cos(u)**.85 if abs(u)<pi/2 else 0)
        return (x, y, z)
    for j in range(13):
        t = j/12
        m.tube(PEARL,[rib(t,(k/10-.5)*pi) for k in range(11)],.54,
               axis=(0,1,0),sides=3)
    for k in range(11):
        u = (k/10-.5)*pi
        m.tube(IVORY,[rib(j/12,u) for j in range(13)],.55,sides=3)
    for k in range(0,10,2):
        m.tube(PEARL, [rib(j/12,((k+j%2)/10-.5)*pi) for j in range(13)],
               .42,sides=3)
    for side in (-1,1):
        fin = []
        for j in range(6):
            f = j/5
            a = rib(.36+.38*f,side*.8)
            b = (side*(8+12*sin(f*pi*.78)),9-18*f,1.3)
            fin.append((b[0],b[1],a[2]-.6))
            m.tube(PEARL,[a,fin[-1],b],.72,axis=(0,1,0),sides=3)
        m.tube(TEAL,fin,.58,sides=3)


def _glory(m):
    # Four separate supports and the 153 m circular skywalk at 56.15 m.
    for i in (-1,1):
        for j in (-1,1):
            x,y = 54*i, 47*j
            m.box(SLATE,x,y,42,42,0,5)
            m.box(GLASS,x,y,39,39,5,41)
            for side in (-1,1):
                m.box(COPPER,x+side*18.5,y,3.8,41,5,41)
                m.box(TEAL,x,y+side*19.4,36,1.6,5,41)
            m.box(PEARL,x,y,42,42,46,2)
    m.ring(COPPER,0,0,76.5,15,48,1.55,48)
    m.ring(SLATE,0,0,75,12,49.55,5.1,48)
    m.ring(COPPER,0,0,76.5,15,54.65,1.5,48)
    # Frame the ring without closing the sight line down the central axis.
    for side in (-1,1):
        x = side*121
        m.box(SLATE,x,18,46,55,0,10)
        m.box(TEAL,x,18,41,50,10,86)
        for dx in (-1,1):
            m.box(PEARL,x+dx*20.5,18,2.2,51,10,87)
        for y in (-7,43):
            for k in range(-2,3):
                m.box(GLASS,x+k*7.2,y,1.5,2.1,10,86)
        m.box(IVORY,x,18,43,52,96,2.3)


def _forum(m):
    # V-shaped convention halls with parallel rooflights. The two hotel slabs
    # sit behind the front corner seen from the lake, leaving a vertical slit.
    m.slab(SLATE,[(0,-153),(150,-3),(0,147),(-150,-3)],0,5)
    for s in (-1,1):
        a = -s*pi/4
        x, y = 68*s, 34
        m.box(GLASS,x,y,117,60,5,17,a)
        m.box(PEARL,x,y,121,65,22,2,a)
        m.box(TEAL,x,y,117,62,24,1,a)
        for j in range(9):
            u,v = _rotate(-55+13.75*j,0,a)
            m.box(IVORY,x+u,y+v,3.8,66,24.4,2.2,a)
        x, y = 39*s, -62
        a = s*pi/4
        m.box(SLATE,x,y,69,29,5,91,a)
        for k in range(11):
            m.box(GLASS,x,y,71,31,12+k*7,1.45,a)
        m.box(PEARL,x,y,71,31,95.5,2,a)
        m.box(TEAL,x,y,59,23,97.5,1.6,a)
    m.lathe(IVORY,0,94,[(0,5),(22,5),(36,26.4),(36,27.8),(0,27.8)],20)
    m.lathe(TEAL,0,94,[(13,27.8),(12,28.4),(0,28.4)],16)


def _west_island(m):
    # A diamond-shaped brace pattern and the paired tapered skybridges.
    m.box(PEARL,4,0,105,165,0,5)
    for s in (-1,1):
        y = s*45
        m.box(SLATE,5,y,73,66,5,10)
        m.box(IVORY,5,y,75,68,14,2.6)
        m.box(TEAL,6,y,46,38,16,177)
        for x in (-17,29):
            for k in (-2,-1,0,1,2):
                m.box(GLASS,x,y+k*6,1.8,1.2,17,176)
            path = [(x, s*(26 if k%2==0 else 64), 17+k*35.3) for k in range(6)]
            m.tube(IVORY,path,1.7,axis=(1,0,0))
        for k in range(-3,4):
            m.box(GLASS,6+6*k,s*64,1.1,1.6,17,176)
        path = [(-17 if k%2==0 else 29, s*64, 17+k*35.3) for k in range(6)]
        m.tube(PEARL,path,1.6,axis=(0,1,0))
        m.box(PEARL,6,y,47,39,193,2)
        m.box(SLATE,6,y,32,24,195,.8)
        bottom = [(-16,s*26,122),(28,s*26,122),(28,s*26,194),(-16,s*26,194)]
        tip = [(-5,0,155),(17,0,155),(17,0,162),(-5,0,162)]
        if s < 0:
            bottom.reverse()
            tip.reverse()
        m.loft(SLATE,[bottom,tip],caps=False)
        for p,q in zip(bottom,tip):
            m.tube(PEARL,[p,q],1.5)
        m.mesh(GLASS, [(-17,s*64,194),(-17,s*26,158),(-5,0,162),(-17,s*26,194)],
               [(0,1,2),(0,2,3)] if s>0 else [(0,2,1),(0,3,2)])


# The two parks have long, irregular sites. Use their real extents for
# clearing infill, and let each model supply its own paving and landscaping.
import leisure_snow as snow
import leisure_ocean as ocean
import leisure_hotels as hotels

ROUND_SITES = SITES[:]
SITES.extend([snow.SITE, ocean.SITE, *hotels.SITES])
CLEAR_POLYS = [snow.CLEAR, ocean.CLEAR, *hotels.CLEARS]


def build(emit):
    """Emit one indexed mesh per landmark and colour in scene coordinates."""
    makers = (_astronomy, _maritime, _drop, _hotel, _fish, _glory, _forum, _west_island,
              snow.build, ocean.build, *hotels.BUILDERS)
    assert len(SITES) == len(makers)
    for site, make in zip(SITES, makers):
        model = _Model()
        make(model)
        model.export(emit, site)
