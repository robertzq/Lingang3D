"""Shanghai Haichang Ocean Park, a hand-built architectural miniature.

Plan, river and rail alignments simplified from OpenStreetMap contributors,
area 29485489 and surrounding ways. Roofs, rides and terrain are illustrative.
Aerial views from Legacy Entertainment, via blooloop:
https://blooloop.com/media-library/legacy-entertainment-shanghai-haichang-ocean-park-overview.jpg?id=56464472
https://blooloop.com/media-library/legacy-entertainment-shanghai-haichang-ocean-park-aerial-photo-2021.jpg?id=56457434
Dimensions are local metres, +X east and +Y north. The river surface belongs
to terrain.py. Do not place a circular plaza under these two separate banks.
"""
from math import atan2, cos, sin, tau, pi, hypot
from random import Random

SITE = ("上海海昌海洋公园", -3.375, 1.723, .56)
# The hotel is included, the parking garage on the north side is separate.
_PERIMETER = [
    (-522,-74),(-385,-125),(-278,-133),(-164,-126),(-122,-112),
    (-83,-96),(-22,-121),(-31,-153),(-7,-207),(41,-248),(105,-274),
    (249,-304),(428,-285),(372,-160),(387,-43),(94,264),(57,178),
    (0,173),(-84,245),(-145,240),(-264,121),(-405,72),(-470,78)]
CLEAR = [(round(SITE[1]+x*.001,6),round(SITE[2]+y*.001,6))
         for x,y in _PERIMETER]

IVORY, PEARL, GLASS = "#fff9eb", "#dce9e7", "#81bcc9"
NAVY, TEAL, BLUE, AZURE = "#294967", "#417f9a", "#3186b2", "#40add0"
ORANGE, GOLD, ROSE = "#ee7336", "#efb554", "#bc5852"
LAGOON, FROTH = "#38bbce", "#99e2e1"
GRASS, LEAF, PINE = "#94c495", "#65a883", "#488f7a"
SAND, WALK, QUAY = "#eddbb7", "#ffefd4", "#76a19b"


def _disc(m, paint, x, y, rx, ry, z, a=0, n=16):
    row = [(x+rx*cos(t)*cos(a)-ry*sin(t)*sin(a),
            y+rx*cos(t)*sin(a)+ry*sin(t)*cos(a),z)
           for t in (i*tau/n for i in range(n))]
    m.mesh(paint,row,[(0,i,i+1) for i in range(1,n-1)])


def _band(m, paint, line, width, z):
    rows = []
    for i,p in enumerate(line):
        q,r = line[max(0,i-1)],line[min(len(line)-1,i+1)]
        a = atan2(r[1]-q[1],r[0]-q[0])
        rows.append([(p[0]-s*width*.5*sin(a),p[1]+s*width*.5*cos(a),
                      p[2] if len(p)>2 else z) for s in (1,-1)])
    m.loft(paint,rows,close=False)


def _deck(m, outline):
    # Ear clipping keeps the quay cut-outs clear of the navigable channel.
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    q = list(range(len(outline)))
    faces = []
    while len(q)>2:
        for i,j in enumerate(q):
            k,l = q[i-1],q[(i+1)%len(q)]
            a,b,c = outline[k],outline[j],outline[l]
            if turn(a,b,c)<=0:
                continue
            if any(min(turn(a,b,p),turn(b,c,p),turn(c,a,p))>=0
                   for p in (outline[v] for v in q if v not in (k,j,l))):
                continue
            faces.append((k,j,l))
            q.pop(i)
            break
        else:
            raise ValueError("Invalid shoreline")
    m.mesh(GRASS,[(x,y,1) for x,y in outline],faces)
    m.loft(QUAY,[[(x,y,z) for x,y in outline] for z in (-5,1)])


def _bridge(m,x,y,w,d,a):
    m.box(PEARL,x,y,w,d,1,2.1,a)
    m.box(SAND,x,y,w,d-3,3.1,.4,a)
    for s in (-1,1):
        t=s*(d/2-1)
        m.box(IVORY,x-t*sin(a),y+t*cos(a),w,1.4,3.1,1.9,a)
        for i in (-.29,.29):
            m.box(QUAY,x-t*sin(a)+i*w*cos(a),y+t*cos(a)+i*w*sin(a),
                  3,3,-5,6,a)


def _ground(m):
    _deck(m,[(-498,-65),(-379,-110),(-289,-124),(-195,-121),(-124,-98),
             (-71,-45),(-14,63),(14,129),(17,164),(-72,190),(-91,237),(-140,226),
             (-264,114),(-396,67),(-465,71)])
    _deck(m,[(-21,-125),(-26,-165),(-4,-205),(43,-244),(104,-270),
             (248,-297),(411,-281),(365,-159),(380,-43),(97,249),
             (86,148),(58,76)])
    for i,p in enumerate([
        [(-452,5),(-349,2),(-258,28),(-163,54),(-125,65),(-89,48),(-34,70),(0,100)],
        [(-166,54),(-130,2),(-127,-42),(-89,-72)],
        [(-199,9),(-242,15),(-327,-5),(-350,-38)],
        [(-136,216),(-99,171),(-73,131),(-101,95),(-124,65)],
        [(57,69),(74,58),(150,32),(176,5),(183,-40),(142,-65),(74,-78),(33,-77),(-5,-104)],
        [(41,-89),(40,-121),(97,-129),(142,-135),(218,-150),(250,-169),(258,-218)],
        [(227,-150),(206,-89),(222,-39),(241,3),(196,61),(140,79)],
        [(137,-133),(169,-104),(226,-94),(279,-108),(331,-119),(353,-147)]]):
        _band(m,WALK,p,22 if i<6 else 17,1.35+.06*i)
    for x,y,w,d in [(-134,45,37,42),(-133,191,28,24),(-84,105,46,34),
                    (-333,-2,28,23),(57,-77,52,43),(171,-91,44,66),
                    (216,-5,45,72),(113,-127,70,22),(300,-106,49,36)]:
        _disc(m,SAND,x,y,w,d,1.93)
    _bridge(m,31,81,79,24,-.46)
    _bridge(m,-44,-81,96,23,-.45)
    for x,y,w,d,a in [(-123,84,24,12,.2),(204,-4,12,23,-.26),
                      (-166,56,8,8,0),(-146,211,10,10,0),(98,-91,15,11,.2)]:
        _disc(m,IVORY,x,y,w+3,d+3,2.1,a)
        _disc(m,LAGOON,x,y,w,d,2.5,a)
    for x,y in [(-146,211),(-166,56)]:
        m.lathe(FROTH,x,y,[(4,2.5),(1.7,4),(1,8),(0,10)],7)


def _mountain(m,x,y,w,d,h,ice):
    # Multiple offset ridges, a stepped snow line and a recessed volcanic vent.
    rnd=Random(491 if ice else 492)
    colors = ([TEAL,GLASS,"#bce1e4",IVORY] if ice else
              ["#bd8f68","#b97753","#9f634d","#885746"])
    def crag(dx,dy,rx,ry,top,peak,n):
        angles=[tau*(i+.16*rnd.random())/n for i in range(n)]
        scale=[rnd.uniform(.83,1.13) for _ in angles]
        prev=None
        for k,(r,t) in enumerate([(1,0),(.91,.35),(.67,.54),(.42,.79),(.20,1)]):
            row=[]
            for a,u in zip(angles,scale):
                z=1 if k==0 else top*(t+rnd.uniform(-.09,.08))
                rr=u*r*rnd.uniform(.88,1.10)
                row.append((dx+rx*(cos(a)*rr+.13*t),dy+ry*(sin(a)*rr-.09*t),z))
            if prev:
                m.loft(colors[k-1],[prev,row])
            prev=row
        if ice or not peak:
            m.loft(colors[-1],[row,[(dx+.17*rx,dy-.14*ry,top*1.12)]])
        else:
            inner=[(dx+rx*(.13+.14*cos(a)),dy+ry*(-.09+.14*sin(a)),.91*top)
                   for a in angles]
            m.loft("#783f36",[row,inner])
            m.loft(ORANGE,[inner,[(dx+.13*rx,dy-.09*ry,.87*top)]])
    crag(x,y,w,d,h,True,17)
    for u,v,k in [(-.6,.14,.65),(.56,.25,.79),(-.42,-.34,.52),(.56,-.31,.45)]:
        crag(x+w*u,y+d*v,w*.49,d*.56,h*k,False,9)
    if ice:
        line=[(-320,-28,11),(-321,-48,10),(-302,-74,10),(-284,-98,9),
              (-271,-100,9),(-251,-87,9),(-231,-94,10),(-215,-106,11),
              (-202,-98,12),(-198,-75,14),(-177,-60,15),(-166,-45,16)]
        m.tube(ROSE,line,2.1)
        for xx,yy,z in line[1:-1]:
            m.box(NAVY,xx,yy,2,2,1,z-1)
        m.box(ROSE,-178,-78,37,22,1,11,.25)
        m.box(IVORY,-178,-78,40,25,12,2,.25)
        m.box(TEAL,-178,-78,33,23,5,5,.25)
    else:
        for v in (-1,1):
            line=[(307+6*v,-218,35),(300+6*v,-228,26),
                  (291+6*v,-243,17),(285+7*v,-253,13),(283+7*v,-263,3.3)]
            _band(m,FROTH,line,7,0)
        line=[(233,-196),(222,-217),(203,-236),(150,-263),(116,-256),
              (62,-228),(48,-205),(81,-178),(111,-135),(173,-122),
              (223,-132),(259,-126),(324,-126),(347,-154),(347,-196),
              (377,-239),(366,-264),(320,-275),(276,-266),(233,-234),(233,-196)]
        _band(m,IVORY,line,13,2.55)
        _band(m,LAGOON,line,9,2.95)


def _stadium(m):
    x,y=-403,0
    _disc(m,PEARL,x,y,56,58,1.9,n=24)
    _disc(m,BLUE,x+6,y,39,45,2.3,n=24)
    _disc(m,LAGOON,x+6,y,34,40,2.7,n=24)
    # Swept open grandstand wrapping the west side of the show pool.
    def fan(r,z):
        return [(x+r*cos(a),y+1.06*r*sin(a),z) for a in
                (pi*.495+i*pi*1.01/16+.13 for i in range(17))]
    m.loft(TEAL,[fan(54,1),fan(54,17)],close=False)
    for j in range(5):
        m.loft((IVORY,GLASS)[j%2],[fan(54-j*4,17-2.6*j),fan(50-j*4,14.4-2.6*j)],close=False)
    m.loft(BLUE,[fan(56,19),fan(56,22),fan(45,24),fan(29,22)],close=False)
    m.loft(IVORY,[fan(29,22),fan(29,20),fan(55,19)],close=False)
    for a,b in zip(fan(56,22)[::2],fan(29,22)[::2]):
        m.tube(PEARL,[a,((a[0]+b[0])/2,(a[1]+b[1])/2,24.8),b],.65)
        m.box(PEARL,*a[:2],1.8,1.8,1,21)
    for s in (-1,1):
        xx,yy=x+34+4*s,y+20*s
        m.box(BLUE,xx,yy,29,37,1,10,-.22)
        rows=[]
        for j in range(8):
            t=pi*j/7
            rows.append([(xx-17*cos(t)+k*4, yy+19*k,11+5*sin(t)) for k in (1,-1)])
        m.loft(IVORY,rows,close=False)
        m.box(FROTH,xx-7,yy,10,40,10,1.4,-.22)


def _hotel(m):
    # Slightly bowed, rounded ocean-liner block, a low concourse and two funnels.
    # https://hotel.haichangoceanpark.com/
    m.box(TEAL,137,124,96,50,1,7,.35)
    m.box(PEARL,137,124,99,53,8,1,.35)
    m.box(GLASS,164,114,43,69,1,8,-.65)
    m.box(IVORY,164,114,46,71,9,1.2,-.65)
    # Long axis is nearly north/south with the centre of curvature to the east.
    def point(t,b=0):
        return (111+.0051*t*t-.22*t+b*.955,141+t+b*.26)
    outline=[point(t,14) for t in (-57,-42,-21,0,21,42,57)]
    outline+=[point(57+10*sin(a),14*cos(a)) for a in (pi*.25,pi*.5,pi*.75)]
    outline+=[point(t,-14) for t in (57,42,21,0,-21,-42,-57)]
    outline+=[point(-57-10*sin(a),-14*cos(a)) for a in (pi*.25,pi*.5,pi*.75)]
    def ring(z,s):
        return [(111+(x-111)*s,141+(y-141)*s,z) for x,y in outline]
    m.loft(TEAL,[ring(1,.94),ring(9,.94)])
    for i in range(5):
        h=8+i*4.6
        m.loft(IVORY,[ring(h,1),ring(h+2.6,1)])
        m.loft(NAVY,[ring(h+2.6,1),ring(h+4.6,1)])
    m.loft(IVORY,[ring(31,1),ring(33,1),ring(33,.94)])
    # Join opposing edges of the curved footprint, avoiding a concave cap fan.
    rows = [[point(t,-14)+(32.84,),point(t,14)+(32.84,)]
            for t in (-57,-42,-21,0,21,42,57)]
    m.loft("#c88d69",rows,close=False)
    for sign in (-1,1):
        xx,yy=point(sign*57)
        idx = 6 if sign>0 else 16
        cap=[(*outline[(idx+j)%len(outline)],32.95) for j in range(5)]
        m.mesh(IVORY,cap,[(0,1,2),(0,2,3),(0,3,4)])
        m.lathe(IVORY,xx,yy,[(0,33),(8.4,33),(7,35),(0,35)],10)
    m.box(IVORY,111,145,18,45,32.9,2,.2)
    m.box(TEAL,111,144,16,41,34.9,1,.2)
    for t in (-9,9):
        xx,yy=point(t)
        m.lathe(ROSE,xx,yy,[(5,35),(4.7,41)],10)
        m.lathe(NAVY,xx,yy,[(4.7,41),(4.7,43),(0,43)],10)
    for t in range(-50,56,15):
        xx,yy=point(t,-10)
        m.box(PEARL,xx,yy,2.4,2.4,1,8)
    m.box(GLASS,158,151,45,22,1,8,-.38)
    m.box(IVORY,158,151,47,24,9,1,-.38)
    m.box(SAND,158,151,42,20,10,.7,-.38)
    m.box(TEAL,104,132,10,29,9,1.5,.27)
    m.box(IVORY,104,132,12,31,10.5,.9,.27)
    for t in range(-47,48,16):
        xx,yy=point(t,-14)
        m.box(PEARL,xx,yy,.84,.9,9,23,.22-t*.01)


def _halls(m):
    _stadium(m)
    # Western seal pool, marine mammal pavilion and blue fan roofs.
    m.box(TEAL,-201,118,67,67,1,15,.78)
    m.box(IVORY,-201,118,70,70,16,2,.78)
    m.lathe(PEARL,-201,118,[(33,18),(30,23),(21,26),(0,26)],16)
    m.lathe(GLASS,-201,118,[(17,26),(12,28),(0,29)],16)
    m.box(NAVY,-292,68,79,49,1,6,.34)
    m.box(IVORY,-292,68,82,52,7,1,.34)
    m.box(LAGOON,-292,68,75,44,8,1,.34)
    m.lathe(TEAL,-269,54,[(26,1),(31,11),(32,14)],16)
    m.lathe(IVORY,-269,54,[(33,14),(33,16),(0,16)],16)
    m.lathe(BLUE,-269,54,[(32,16),(27,20),(9,23),(0,23)],16)
    # Penguin pavilion and adjoining circular theatre with scalloped eaves.
    m.box(GOLD,-86,22,68,48,1,12,-.36)
    m.box(ROSE,-86,22,72,51,13,3,-.36)
    m.box(IVORY,-86,22,63,47,16,2,-.36)
    m.box(BLUE,-86,22,56,39,18,1.1,-.36)
    for x,y in [(-106,5),(-63,-5),(-107,49)]:
        m.lathe(IVORY,x,y,[(5,3),(5,18),(6,20)],8)
        m.lathe(TEAL,x,y,[(6,20),(3.2,25),(0,28)],8)
    for color,profile in [(ROSE,[(21,1),(24,13)]),(GOLD,[(24,13),(25,16)]),
                          (IVORY,[(25,16),(22,19)]),(AZURE,[(22,19),(11,24),(0,25)]),
                          (GOLD,[(4,24),(2,27),(0,30)])]:
        m.lathe(color,-57,56,profile,16)
    # Coral pavilion in the centre of the roller-coaster loop.
    m.lathe(TEAL,95,0,[(31,1),(31,13)],20)
    m.lathe(IVORY,95,0,[(31,13),(35,14),(35,16),(26,17)],20)
    m.lathe(BLUE,95,0,[(26,17),(24,18),(15,20),(0,21)],20)
    m.lathe(GLASS,95,0,[(11,21),(6,23),(0,23)],12)
    for i in range(15):
        t=tau*i/15
        m.box(PEARL,95+31*cos(t),31*sin(t),2,1.6,1,13,t)
    # Dolphin theatre, auditorium shell and east wing.
    m.box(PEARL,301,15,115,34,1,16,-.78)
    m.box(IVORY,301,15,118,37,17,2,-.78)
    m.box(GLASS,301,15,95,29,19,1,-.78)
    m.box(TEAL,257,-30,79,65,1,16,-.76)
    m.box(PEARL,257,-30,83,69,17,2,-.76)
    m.box(GLASS,353,-49,37,31,1,12,.05)
    m.box(PEARL,353,-49,39,33,13,2,.05)
    m.lathe(TEAL,282,-73,[(35,1),(38,17),(37,20)],20)
    def shell(k):
        return [(282+(38*k*cos(a)), -73+37*k*sin(a),
                 32-12*k*k+4*k*sin(3*a+.5)) for a in (tau*i/24 for i in range(24))]
    m.loft(IVORY,[[(x,y,z-2) for x,y,z in shell(1)],shell(1)])
    m.loft(BLUE,[shell(1),shell(.66),shell(.27)])
    m.loft(FROTH,[shell(.27),[(282,-73,33)]])
    for i in range(0,24,4):
        m.tube(IVORY,[shell(k)[i] for k in [1,.66,.27]],.85)
    # Dark-ride hall and glazed observation tower.
    m.box(TEAL,146,-200,103,68,1,18,-.35)
    m.box(IVORY,146,-200,105,70,19,2,-.35)
    m.box(LEAF,146,-200,98,64,21,.9,-.35)
    for dx in range(-40,43,16):
        m.box(PEARL,146+dx*cos(.35),-200-dx*sin(.35),2.1,62,21.7,.5,-.35)
    m.lathe(AZURE,115,-166,[(16,1),(17,21),(11,24),(0,25)],14)
    m.lathe(IVORY,115,-166,[(17,17),(18,19),(17,20)],14)
    # Stepped towers of the ochre-coloured restaurant on the inner shore.
    m.box("#d59d5e",19,-175,39,78,1,10,.51)
    m.box(SAND,19,-175,41,80,11,1.8,.51)
    for x,y,r,h in [(-3,-145,11,18),(5,-167,9,21),(20,-187,15,23),
                    (32,-210,10,18),(41,-155,12,14),(45,-182,13,16)]:
        m.lathe(GOLD,x,y,[(r,1),(r,h),(r+1,h+1),(0,h+1)],10)
        m.lathe(WALK,x,y,[(r+1,h+1),(r*.85,h+2),(0,h+2)],10)
        m.lathe("#e8a247",x,y,[(r*.85,h+2),(r*.43,h+5),(0,h+8)],10)


def _spline(pts,n=4):
    ring=pts[-1:]+pts+pts[:2]
    out=[]
    for a,b,c,d in zip(ring,ring[1:],ring[2:],ring[3:]):
        for j in range(n):
            t=j/n
            out.append(tuple(v+t*.5*(w-u+t*(2*u-5*v+4*w-q+t*(3*(v-w)+q-u)))
                             for u,v,w,q in zip(a,b,c,d)))
    return out+[out[0]]


def _coaster(m):
    # OSM centreline crosses the canal twice. Heights and cant are interpretive.
    ribbon=[(-89,150,9),(-90,112,7),(-88,95,7),(-79,87,8),(-41,92,12),
            (-11,80,21),(27,62,15),(51,50,11),(71,34,13),(101,43,16),
            (140,52,21),(151,47,20),(150,32,14),(136,21,10),(139,-13,8),
            (111,-51,13),(77,-37,21),(24,-29,27),(31,-12,23),(77,41,8),
            (96,46,8),(109,60,7),(71,85,10),(51,96,17),(20,112,30),
            (-9,128,21),(-21,151,13),(-57,161,8),(-82,155,9)]
    line=_spline(ribbon)
    def section(i,s):
        before,after=line[i-1],line[(i+1)%(len(line)-1)]
        x,y,z=line[i]
        a=atan2(after[1]-before[1],after[0]-before[0])
        return (x-s*sin(a),y+s*cos(a),z)
    for s in (-1.45,1.45):
        rail=[section(i,s) for i in range(len(line)-1)]
        m.tube(ORANGE,rail+[rail[0]],.85,sides=3)
    _band(m,"#db572c",line,2.1,0)
    for i in range(0,len(line)-1,3):
        m.tube(GOLD,[section(i,-1.5),section(i,1.5)],.58,sides=3)
        x,y,h=line[i]
        footing=-5 if -12 < x < 56 and 52 < y < 122 else 1
        for s in ([-1,1] if h>12 else [0]):
            a,b,_=section(i,s*.25*h)
            m.tube("#565583",[(a,b,footing),(x,y,h)],1.12,axis=(0,1,0))
    for i in (33,34,35):
        x,y,h=line[i]
        xx,yy,_=line[i+1]
        a=atan2(yy-y,xx-x)
        m.box(TEAL,x,y,5,3.8,h+.3,2.2,a)
        m.box(GOLD,x,y,4,3.5,h+2.5,.8,a)
    m.box(PEARL,-84,128,24,39,1,5,-.03)
    m.box(AZURE,-84,128,26,41,12,2,-.03)
    for x in (-95,-73):
        for y in (111,144):
            m.box(PEARL,x,y,2,2,6,6)


def _cable(m):
    a,b=(-189,-69,33),(269,-156,33)
    for x,y,h in [a,b]:
        m.box(NAVY,x,y,22,14,1,h-1,-.18)
        m.box(GLASS,x,y,26,18,h-5,6,-.18)
        m.box(IVORY,x,y,28,20,h+1,2,-.18)
    def point(t):
        return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),32-4*sin(t*pi*4)**2)
    m.tube(NAVY,[point(j/24) for j in range(25)],.68,sides=3)
    for i in [1,2,3]:
        x,y,z=point(i/4)
        m.box(PEARL,x,y,3,3,1,z-1)
        m.box(TEAL,x,y,4,8,z-2,2.1)
    for i in range(8):
        x,y,z=point((i+.5)/8)
        m.box(NAVY,x,y,1,1,z-2,2)
        m.box((ROSE,GOLD,BLUE)[i%3],x,y,6,5,z-7,5,-.18)
        m.box(GLASS,x,y,6.2,5.2,z-5.6,2.4,-.18)


def _entrance(m):
    # Crescent of low galleries and the round, sea-coloured entrance crest.
    x,y=-126,181
    def point(u,v,z):
        return x+.71*u-.704*v,y+.704*u+.71*v,z
    m.box(SAND,-127,159,84,33,1,8,.77)
    m.box(IVORY,-127,159,86,34,9,1,.77)
    for s in (-1,1):
        pts=[point(s*(12+i*8),i*i*.34,10.5) for i in range(6)]
        m.tube(IVORY,pts,4.7)
        for xx,yy,_ in pts[1:]:
            m.lathe(GOLD,xx,yy,[(2,1),(1.15,4),(1.15,9),(2,11)],5)
        xx,yy,_=pts[-1]
        m.lathe(SAND,xx,yy,[(10,1),(10,11),(8,12)],8)
        m.lathe(IVORY,xx,yy,[(10,11),(8,13),(6,16),(0,18)],8)
        m.lathe(BLUE,xx,yy,[(5.5,16),(2,20),(0,24)],8)
        m.tube(GOLD,[point(21*s,0,19),point(14*s,0,3),point(9*s,0,16)],1.35)
    crest=[point(10*cos(tau*i/18),0,13+10*sin(tau*i/18)) for i in range(19)]
    m.tube(GOLD,crest,1.6,axis=(-.704,.71,0))
    m.loft(TEAL,[crest[:-1],[point(0,.5,13)]])
    for s in (-1,1):
        m.tube(GLASS,[point(0,1,5),point(0,1,13),point(s*6,1,18),
                      point(s*1.6,1,16)],1,axis=(-.704,.71,0))
    for i in (-1,0,1):
        m.box(GLASS,-96+i*8,160+i*8,8,22,10,1.6,.77)


def _carousel(m):
    for x,y,r,k in [(58,-62,12,1),(166,-92,17,1.3)]:
        m.lathe(ROSE,x,y,[(r,1),(r,4),(0,4)],12)
        m.lathe(GOLD,x,y,[(3,4),(3,13*k)],8)
        for i in range(12):
            t=tau*i/12
            if i%2==0:
                m.box(IVORY,x+r*.77*cos(t),y+r*.77*sin(t),1.4,1.4,4,10*k)
            a=(x+r*cos(t),y+r*sin(t),11*k)
            b=(x+r*cos(t+pi/6),y+r*sin(t+pi/6),11*k)
            m.mesh(IVORY if i%2 else ROSE,[a,b,(x,y,17*k)],[(0,1,2)])
        m.lathe(GOLD,x,y,[(2.6,16*k),(2,18*k),(0,20*k)],8)
    for xx,yy,w,d,a in [(18,-60,18,21,.16),(153,-38,12,24,-.25),
                         (-135,117,35,17,.25),(-322,31,23,14,.1),
                         (354,-106,27,22,-.25),(60,-115,17,13,-.1)]:
        m.box(SAND,xx,yy,w,d,1,7,a)
        m.box(IVORY,xx,yy,w+3,d+2,8,1,a)
        m.box(TEAL,xx,yy,w-2,d-2,9,1,a)


def _planting(m):
    rnd=Random(1770)
    for x,y in [(-453,-31),(-419,-87),(-345,-62),(-334,-88),(-269,-111),
                (-378,44),(-325,6),(-273,11),(-228,50),(-186,26),
                (-150,-25),(-143,-67),(-111,-66),(-108,-35),(-76,-37),
                (-40,18),(-45,110),(-132,101),(-46,140),(-62,173),
                (-21,114),(-19,80),(-160,111),
                (52,48),(59,18),(15,-39),(0,-70),(9,-91),(4,-125),
                (104,-57),(125,-102),(117,-125),(88,-153),(94,-240),
                (59,-210),(62,-187),(169,-265),(224,-263),(250,-267),
                (298,-288),(346,-282),(382,-266),(356,-185),(334,-120),
                (364,-90),(326,-63),(233,49),(209,82),(176,131),
                (150,-20),(158,12),(178,49),(213,-73),(214,-116),
                (86,143),(88,189),(146,182),(99,108)]:
        _disc(m,LEAF,x,y,14,10,2.05,rnd.uniform(-.8,.8),8)
        for j in range(2):
            xx,yy=x+rnd.uniform(-9,9),y+rnd.uniform(-6,6)
            r=rnd.uniform(3.6,7.5)
            m.lathe((PINE,"#78b584")[j],xx,yy,
                    [(r*.49,1.9),(r,r*.98),(0,r*1.91+2)],4)


def build(m):
    """Append the park and its waterside hotel to a local landmarks._Model."""
    _ground(m)
    _mountain(m,-248,-52,83,53,45,True)
    _mountain(m,306,-205,62,69,41,False)
    _halls(m)
    _hotel(m)
    _entrance(m)
    _carousel(m)
    _coaster(m)
    _cable(m)
    _planting(m)
