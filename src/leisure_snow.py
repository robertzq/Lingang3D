"""上海耀雪冰雪世界 · iconic exterior, in local metres.

OpenStreetMap ways 1316726163 (site), 1107727284 and 1316726162 (footprints).
Roof and facade studies:
https://www.eeo.com.cn/2024/0816/679840.shtml
https://finance.sina.com.cn/jjxw/2024-01-04/doc-inaakiew3749239.shtml
https://obj.shine.cn/files/2024/07/26/8fee342e-9b68-46cb-81df-d58419d2b611_0.jpg
https://www.gzw.sh.gov.cn/shgzw_zxzx_gqdt/20230411/5f62be1715f541e5a9fdacb4df4261ce.html
https://bbs.co188.com/thread-10536950-1-1.html
The slopes are inside the opaque venue. The roof panel skier is a schematic
pixel motif. The Crowne Plaza shares the waterpark's north-end joint and is
rendered separately. View looking NE from the WSW at about 27 degrees.
"""
from math import cos, sin, pi, tau, hypot, atan2
import random

SITE = ("上海耀雪冰雪世界", -3.32645, 2.41715, .277)
CLEAR = [(-3.4185, 2.58406), (-3.5397, 2.39282), (-3.49372, 2.35361),
         (-3.35642, 2.22842), (-3.32836, 2.23258), (-3.06272, 2.47431)]
SNOW = '#f8fdff'
ICE = '#cde6f4'
SKY = '#bde7fd'
AZURE = '#62b8ec'
FROST = '#91d6ff'
BLUE = '#286ac6'
DEEP = '#1a488e'
GLASS = '#27536e'
EDGE = '#789da9'
STEEL = '#5b7e96'
MIRROR = '#42768d'
BASE = '#23445d'
CYAN = '#3fdae4'
TEAL = '#1c9bc1'
PAVING = '#dfebee'
SLIDE = '#ea4161'
CEDAR = '#9a583a'
AMBER = '#ffb457'


def _slope(x):
    # The low eave bends into a steep plane and then levels at the high landing.
    t = max(0, min(1, (x - 23.) / 249.))
    return 40.6 + 35.4 * (3 - 2*t) * t*t


def _decor(m, a, b, h, count, low=5., relief=2.65, base=GLASS):
    """Folded metal cassette ribbons over the blue curtain wall, outside on right."""
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    L=hypot(dx,dy)
    nx,ny=dy/L,-dx/L
    def v(t,z,d=0):return (x+t*dx+d*nx,y+t*dy+d*ny,z)
    def q(c,a,b,d,e):m.mesh(c,[a,b,d,e],[(0,1,2),(0,2,3)])
    def H(t):return h(x+dx*t) if callable(h) else h
    for i in range(count):
        left=i/count; right=(i+1)/count
        q(base,v(left,0),v(right,0),v(right,H(right)),v(left,H(left)))
        q(BASE,v(left,low-.69,.31),v(right,low-.69,.31),v(right,low,.31),v(left,low,.31))
        # Recessed joints, offset rhomboids and the stepped ice colour break.
        def pt(u,z,d):
            t=(i+u)/count
            return v(t,low+(H(t)-low)*z,.47+relief*d)
        u=.32 if i%2 else .68
        w=.25+.07*((i*7)%4)
        a0=pt(.065,.01,.22); b0=pt(.932,.01,.4); c0=pt(u,.03,.89)
        a1=pt(.055,w*.74,.27); b1=pt(.94,w*.89,.5); c1=pt(1-u,w+.142,.94)
        a2=pt(.04,.596+.14*(i%2),.57); b2=pt(.957,.49+.09*(i%4),.4); c2=pt(u,.782,.95)
        a3=pt(.036,1.,.86); b3=pt(.965,1.,.86); c3=pt(.56,.963,1.34)
        q(BLUE,a0,c0,c1,a1);q(DEEP if i%3==1 else BLUE,c0,b0,b1,c1)
        q(AZURE,a1,c1,c2,a2);q(FROST,c1,b1,b2,c2)
        q(SKY,a2,c2,c3,a3);q(ICE,c2,b2,b3,c3)
        m.mesh(SNOW,[a3,c3,b3],[(0,1,2)])
        q('#497ea9',a0,a3,v(left,H(left)),v(left,low))
        q('#255482',b0,v(right,low),v(right,H(right)),b3)
        q(SNOW,v(left,H(left)),a3,b3,v(right,H(right)))
        q(EDGE,v(left,.38,.23),v(left+.037/count,.38,.23),
          v(left+.037/count,low,.23),v(left,low,.23))


def _curtain(m,a,b,H,n,floors,diamond=True):
    """A gridded glass face, with a diagonal veil at the hotel and main entrance."""
    x,y=a;dx,dy=b[0]-x,b[1]-y;L=hypot(dx,dy)
    def p(i,z,d=0):return x+dx*i/n+dy/L*d,y+dy*i/n-dx/L*d,z
    def pane(c,i,j,z,t,d):m.mesh(c,[p(i,z,d),p(j,z,d),p(j,t,d),p(i,t,d)],[(0,1,2),(0,2,3)])
    pane(BASE,0,n,0,H,.11)
    for i in range(n):
        pane([GLASS,MIRROR,GLASS,'#34637e'][i%4],i+.018,i+.982,3,H-.4,.35)
    for i in range(floors):
        h=3+(H-4)*i/floors
        pane(BASE,0,n,h,h+.41,.46)
    if diamond:
        dr=(H-6.)/4
        for j in range(4):
            for i in range(n//3):
                l,r=i*3,(i+1)*3
                for sign in [1,-1]:
                    u,t=3+j*dr,3+(j+1)*dr
                    if sign<0:u,t=t,u
                    m.mesh(EDGE,[p(l,u,.62),p(r,t,.62),p(r,t+.54,.62),p(l,u+.54,.62)],[(0,1,2),(0,2,3)])
    pane(ICE,0,n,H-.46,H+.34,.75)


def _snow_hall(m):
    # Coordinates are aligned with Yinfei Road. The northeast end follows the
    # wedge of the site; the narrow Vignette facade closes that end of the hall.
    a,b,c,d,e,f=(17.30,1.52),(326.98,-1.40),(344.89,13.995),(262.239,151.185),(-.075,134.684),(3.454,14.17)
    m.slab(BASE,[(x*.997+.49,y*.995+.316) for x,y in (a,b,c,d,e,f)],.08,5.11)
    _decor(m,a,b,_slope,18)
    _curtain(m,b,c,76,6,17,False)
    _curtain(m,c,d,76,33,18)
    _decor(m,d,(104.104,141.238),_slope,9)
    _decor(m,(104.104,141.238),e,_slope,6)
    _decor(m,(.81,105.),f,_slope,5)
    _curtain(m,f,a,40.6,6,9)
    _curtain(m,(-1.212,159.),(.81,105.),41.,12,10)
    # Model the continuous roof in strips using matching ridge samples.
    def plan(u,v):
        return 2.47-2.50*v+u*(338.3-76.03*v),1.64-3.11*u+v*(133.13+19.32*u)
    def roof(u,v,lift=0):
        x,y=plan(u,v)
        return x,y,_slope(x)+lift
    def base(u,v):
        # Pin the two cut corners to the footprint. Keep the upper landing flush
        # with the hotel roof rather than stretching the solar field over it.
        if v == 0:
            x,y=17.30+(326.98-17.30)*u,1.52-2.92*u
        else:
            t=(v-.1)/.9
            x1,y1=(3.454-3.529*t,14.17+120.514*t)
            x2,y2=(344.89-82.651*t,13.995+137.19*t)
            x,y=x1+u*(x2-x1),y1+u*(y2-y1)
        return x,y,_slope(x)
    for j in range(10):
        rows=[]
        for i in range(21):rows.append([base(i/20,j/10),base(i/20,(j+1)/10)])
        m.loft(SNOW,rows[::-1],close=False)
    # The familiar orange and blue skier is formed by bands of photovoltaics.
    # Draw the figure analytically on a regular grid so each cell follows the roof.
    strokes=[
        ((9,10),(17,10),1.14,'#eb814b'),((17,10),(25,15),1.27,BLUE),
        ((25,15),(31,10),1.03,BLUE),((18,12),(23,15),.97,'#f08742'),
        ((16,11),(20,6),.94,BLUE),((20,6),(29,9),.93,'#ee7444'),
        ((12,10),(11,5),.83,BLUE),((11,5),(15,4),.81,BLUE),
        ((16,10),(22,19),.56,'#ee7444'),((21,18),(34,3),.29,'#ff8a45'),
        ((20,19),(35,7),.28,BLUE)]
    def distance(x,y,p,q):
        dx,dy=q[0]-p[0],q[1]-p[1]
        t=max(0,min(1,((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy)))
        return hypot(x-p[0]-t*dx,y-p[1]-t*dy)
    def cell(i,j):
        outer=False
        if hypot(i-10,j-12.4)<1.71:return '#f99843'
        if hypot(i-10,j-12.4)<2.59:outer=True
        for p,q,r,c in strokes:
            h=distance(i,j,p,q)
            if h<r:return c
            if h<r+.84:outer=True
        if outer:return SNOW
        if abs(j-(12+7*sin(i*.251)))<.42:return '#ced5ea'
        return ['#3c5570','#516a89','#45617e','#445878'][(i//4+j//3)%4]
    nu,nv=40,22
    for i in range(nu):
        for j in range(nv):
            if i==0 or (i==39 and (j<3 or j>16)):continue
            def pt(dx,dy):
                return roof(.047+.883*(i+dx)/nu,.038+.918*(j+dy)/nv,.53)
            m.mesh(cell(i,j),[pt(.036,.062),pt(.964,.062),pt(.964,.938),pt(.036,.938)],[(0,1,2),(0,2,3)])
    # Frosted high-end hotel parapet and plant housings.
    for j in range(4):
        x,y=plan(.941,.169+.197*j)
        m.box(ICE,x,y,8.5,20.,76.05,1.79,.541)
        for i in [-1,1]:
            m.box(STEEL,x-2.625*i,y+4.38*i,5.17,6.24,77.842,1.17,.541)
    # The lower maintenance deck is visible in the SW view, in front of the PV field.
    for j in range(9):
        x,y=plan(.030,.135+.095*j)
        m.box(EDGE,x,y,9.8,8.1,40.61,3.78)
        m.box(ICE,x,y,10.,8.34,44.37,.39)
        for k in [-1,1]:
            m.box(STEEL,x+k*2.34,y,3.8,6.51,44.74,.16)
    # Recessed entrance under the glazed seam between the snow and water halls.
    for j in range(3):
        m.box(PAVING,-7.+2*j,131.2,17.4,60.-j*1.1,.10+j*.236,.237,-3.09)
    m.box(SKY,-4.76,131.2,13.8,48.,7.36,.74,.037)
    m.box(SNOW,-11.28,130.96,1.28,48.,7.62,.83,.037)
    for j in range(7):
        y=110.53+6.86*j
        m.box(ICE,-10.52-.036*(y-131),y,.59,.58,.84,6.58)
        m.box('#ecc896',-2.48-.036*(y-131),y,1.34,5.74,.842,4.93)
    for j in range(3):
        m.box(EDGE,-2.76,132.,1.15,54.,12+j*9,.66,.037)
    # Tapered roof of the entry and the glass apex seen between ice panels.
    m.mesh(MIRROR,[(-1.20,159,41),(.813,105,41),(-.21,131.43,46.37)],[(0,1,2)])
    m.tube(SNOW,[(-1.20,159,41),(-.21,131.43,46.37),(.813,105,41)],.66)


def _hut(m,x,y,w,d,z,h):
    m.box('#e8b57b',x,y,w,d,z,h)
    for s in [-1,1]:
        m.box(CEDAR,x+s*w*.442,y,1.1,d+.3,z,h)
        ridge=[(x+s*(w*.5+.79),y+t*(d*.5+.396),z+h-.361) for t in [-1,1]]
        top=[(x,y+t*(d*.5+.396),z+h+w*.258) for t in [-1,1]]
        m.mesh('#c55f3a' if s==1 else '#eb9161',ridge+top,[(0,1,2),(1,3,2)] if s==1 else [(0,2,1),(1,2,3)])
        m.mesh(CEDAR,[(x+t*w*.5,y+s*d*.5,z+h-.261) for t in [-1,1]]+[(x,y+s*d*.5,z+h+w*.258)],[(0,1,2) if s==-1 else (0,2,1)])
        for i in [-1,0,1]:
            m.box(GLASS,x+.255*i*w,y+s*d*.502,w*.151,.24,z+1.304,h*.537)


def _water(m):
    # Exact joint with the separately modelled, angled Crowne Plaza.
    a,b,c,d,e,f,g=(-.075,134.684),(104.104,141.238),(101.70,195.71),(117.066,262.208),(39.358,245.66),(2.807,243.569),(-10.995,228.56)
    m.slab(GLASS,[a,b,c,d,e,f,g],0,38.91)
    m.slab('#fff1db',[a,b,c,d,e,f,g],38.91,.10)
    _decor(m,d,e,41,5)
    _decor(m,e,f,41,2)
    _decor(m,g,(-1.212,159),41.,4)
    _curtain(m,f,g,41.,6,9,False)
    # Roof pools with a shallow winding lazy river.
    def pool(x,y,rx,ry):
        pts=[(x+rx*(1+.114*sin(a*3))*cos(a),y+ry*(1+.122*cos(a*4))*sin(a))
             for a in [tau*i/17 for i in range(17)]]
        for k,z,col in [(1.074,39.112,SNOW),(1.,39.296,CYAN),(.769,39.337,'#53cdea')]:
            m.mesh(col,[(x+(u-x)*k,y+(v-y)*k,z) for u,v in pts]+[(x,y,z)],[(17,i,(i+1)%17) for i in range(17)])
    pool(38,194,24,13)
    pool(74,222,13,12)
    pool(73,165,10,13)
    pool(18,167,9,9)
    def sweep(points,n=3):
        p=[points[0]]+points+[points[-1]]
        line=[]
        for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
            for j in range(n):
                t=j/n
                line.append(tuple(y+.5*t*((z-x)+t*(2*x-5*y+4*z-w+t*(3*y-3*z+w-x))) for x,y,z,w in zip(a,b,c,d)))
        return line+[points[-1]]
    river=sweep([(15,154,39.42),(29,155,39.42),(41,161,39.42),(53,172,39.42),(50,179,39.42),(36,173,39.42),(25,180,39.42),(8,174,39.42),(7,158,39.42),(15,154,39.42)])
    m.tube('#5adbef',river,2.47,sides=5)
    m.box('#c97446',17,167,5.3,5.41,39.46,4.65)
    m.lathe(SLIDE,17,167,[(0,43.63),(5.3,43.67),(0,47.6)],8)
    # Jagged artificial cliff and the five-lane rainbow slide along the west parapet.
    rng=random.Random(193)
    for i in range(13):
        x=10.74+5.68*max(0,i-8);y=206+min(i,8)*3.68
        h=11.6+12*sin(pi*i/13)+rng.uniform(-3.47,3.9)
        rows=[]
        for k,z in [(1.,38.921),(.823,39.+h*.72),(.372,39.+h)]:
            rows.append([(x+k*cos(a)*rng.uniform(5.8,9.),y+k*sin(a)*rng.uniform(4.4,7.),z+rng.uniform(-1.8,1.8)) for a in [tau*j/6 for j in range(6)]])
        m.loft(rng.choice(['#7f838e','#a9a29d','#696674','#8c909d']),rows,caps=True)
    for j,col in enumerate([SLIDE,'#ff8b3a','#ffe44e','#9ed54b',TEAL]):
        x=-3.41+j*1.296
        pts=sweep([(x,226,57.4),(x+1.2,217,55.36),(x+2.7,198,44.43),(x+4.61,176.,40.761),(x+5.1,157.,40.479)],5)
        m.mesh(col,[(xx+dx,y,z) for xx,y,z in pts for dx in [-.641,.641]],
               [face for t in range(0,2*len(pts)-2,2)
                for face in ((t,t+2,t+1),(t+1,t+2,t+3))])
    # Interlaced turquoise, navy and red flumes above the shallow pools.
    tubes=[[(26,231,62),(42,232,61.6),(57,228,60.),(61,217,58),(52,214,56),(42,220,54),(32,217,52),(32,206,49),(42,204,47),(54,208,44),(69,218,40.86)],
           [(21,226,59),(36,227,57),(53,234,55),(65,232,53),(62,224,51),(48,221,49),(42,212,47),(55,216,44),(66,225,41.21)]]
    for j,pts in enumerate(tubes):
        for i,(x,y,z) in enumerate(pts[1:-1]):
            if i%2==0:m.box('#3b6076',x,y,.86,.79,39,z-39)
        seq=sweep(pts,4)
        for k in range(len(pts)-1):
            paint=(CYAN if j==0 else '#264fbe') if k%4!=2 else SLIDE
            m.tube(paint,seq[k*4:k*4+5],1.75 if not j else 1.38,sides=6)
    for x,y,w,d,h in [(32,218,11,17,12),(46,227,10,12,9),(86,238,8,10,8),(91,216,10,15,7),(93,200,12,13,8),(76,194,20,11,10),(76,180,11,9,6),(89,169,9,13,11),(91,151,10,9,7),(55,187,11,9,6),(54,155,10,7,5)]:
        _hut(m,x,y,w,d,39.015,h)
    # Glass entrance plaza and two blue pointed kiosks in the elbow between halls.
    m.slab(PAVING,[(103.89,141.24),(247.,150.31),(217.,197.25),(159.,220.372),(107.,201.64)],.11,.428)
    for x,y,s in [(146,167,1.),(159,173,.54)]:
        m.lathe('#f8f1dc',x,y,[(10*s,.527),(10*s,13*s),(12*s,14*s),(0,14*s)],8)
        m.lathe(MIRROR,x,y,[(9.13*s,13*s),(9.13*s,19*s),(0,19*s)],8)
        m.lathe('#3264ae',x,y,[(0,19*s),(10.3*s,19*s),(0,34*s)],8)
        m.ring(ICE,x,y,10.2*s,1.2*s,17.66*s,1.44*s,8)
    for x,y in [(126,177),(158,188),(177,175),(185,160)]:
        m.box('#7aab73',x,y,17.,5.,.544,.365,.065)
        for t in [-1,1]:m.lathe('#488c72',x+t*5.12,y,[(0,.89),(2.93,2.05),(2.16,4.26),(0,6.21)],6)
    m.lathe(EDGE,213,198,[(0,.5),(8.,.5),(8.5,1.19),(0,1.2)],14)
    m.lathe(TEAL,213,198,[(0,1.21),(7.,1.21),(7.,1.29),(0,1.29)],14)
    m.lathe(SNOW,213,198,[(.88,1.26),(1.41,4.13),(0,7.44)],6)


def _site(m):
    # Low stone surround, green setbacks along the northwest edge and gate forecourt.
    apron=[(-14,8),(9,-7),(361,-8),(177,306),(-37,249)]
    m.slab('#e8e3d6',apron,.012,.063)
    m.slab('#9cb88c',[(158.,277.),(204.,229.),(218.,224.),(174.,302.),(143.,293.)],.079,.105)
    m.slab('#93b699',[(-36,248),(-27,191),(-20,211),(-16,238)],.077,.122)
    m.slab('#93b699',[(-36,248),(-16,238),(158,277),(143,293)],.077,.122)
    for i in range(24):
        x=-20.+i*8.24
        y=245.+(x+20.)*.261+1.69*sin(i*1.73)
        r=3.15+1.35*cos(1.72*i)
        m.lathe(['#549372','#74ad75','#499275'][i%3],x,y,
                [(0,.206),(r,3.07),(.89*r,5.42),(0,6.13+r*.66)],5)
    for i in range(12):
        x=-16.08-i*.82
        y=55.+i*10.96
        m.lathe('#4b9975' if i%2 else '#79b779',x,y,[(0,.085),(3.,2.76),(0,7.93)],5)
    # White triangular entrance frames in the drop-off lane.
    for y in (67.,187.):
        p=[(-14.,y-17.,.451),(-17.,y-13.,9.81),(-18.,y+18.,.54)]
        m.tube(SNOW,p,.49,sides=4)
        m.tube(ICE,[(x+4,v,z) for x,v,z in p],.52,sides=4)
        for i in range(3):
            m.tube(ICE,[p[i],(p[i][0]+4,p[i][1],p[i][2])],.37,sides=4)


def build(m):
    """Write only local geometry. Landmark export applies the city transform once."""
    local=type(m)()
    _site(local)
    _snow_hall(local)
    _water(local)
    # Rotate the drawing to match the long Yinfei Road facade, then re-centre in metres.
    c,s=cos(42.6*pi/180),sin(42.6*pi/180)
    for paint,(points,faces) in local.parts.items():
        m.mesh(paint,[(c*x-s*y-13.55,s*x+c*y-182.15,z) for x,y,z in points],faces)
