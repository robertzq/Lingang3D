"""Three visitor hotels. Footprints are in kilometres east/north of Dishui Lake.
All geometry below is in unexaggerated metres. The tower setbacks, facade modules
and heights are illustrative. No photographs or aerial pixels are embedded.

Crowne Plaza, Hucheng Ring Road 2088, building 2. Joint to OSM 1316726162.
https://www.ihg.com.cn/crowneplaza/hotels/cn/zh/shanghai/shasy/hoteldetail
https://digital.ihg.com/is/image/ihg/crowne-plaza-shanghai-9957111464-4x3
Holiday Inn, West Huanhu No.3 Road 1199. Court follows OSM way 449258532.
https://www.ihg.com/holidayinn/hotels/cn/zh/shanghai/shadl/hoteldetail
https://digital.ihg.com/is/image/ihg/holiday-inn-shanghai-6891677171-4x3
Hyatt Regency, 1-3 Lane 18 Ziduan Road. Lakefront part of OSM 1315963923.
https://www.hyatt.com/hyatt-regency/zh-CN/sharl-hyatt-regency-shanghai-lingang
https://www.lingang.gov.cn/html/website/lg/English/Services/Leisure/2007690735011319810.html
Alignment checked against Esri World Imagery and local OpenStreetMap data.
"""
from math import atan2, cos, sin, tau, hypot

SITES = [
    ("上海冰雪世界皇冠假日酒店", -3.387, 2.505, .078),
    ("上海滴水湖假日酒店", -2.296, .687, .091),
    ("上海临港凯悦酒店", -.667, 1.255, .132),
]
CLEARS = [
    [(-3.43131, 2.50725), (-3.40172, 2.54485), (-3.32977, 2.52492),
     (-3.33705, 2.50227), (-3.35162, 2.49547), (-3.38623, 2.5077),
     (-3.39625, 2.50453), (-3.41037, 2.48143), (-3.39761, 2.4479)],
    [(-2.325, .748), (-2.36, .638), (-2.27, .612), (-2.237, .722)],
    [(-.77, 1.23), (-.749, 1.162), (-.689, 1.192), (-.551, 1.254),
     (-.591, 1.35), (-.69, 1.309)],
]

GLASS = '#27536e'
STEEL = '#789da9'
ICE = '#cde6f4'
INK = '#23445d'
BLUE = '#42768d'
WHITE = '#f8fdff'
GOLD = '#cea465'
WARM = '#ffd698'
PALE = '#f3e8cf'
BASALT = '#445563'


def _place(m, model, a, x=0., y=0.):
    c, s = cos(a), sin(a)
    for paint, (points, faces) in model.parts.items():
        m.mesh(paint, [(x+c*u-s*v, y+s*u+c*v, z) for u,v,z in points], faces)


def _facade(m, a, b, z0, z1, nx, nz, colors, edge=.25, gap=.2):
    """Inset-looking panes against a solid spandrel. Outside on right of a–b."""
    x,y = a
    u,v = b[0]-x, b[1]-y
    d = hypot(u,v)
    x += v/d*edge
    y -= u/d*edge
    for j in range(nz):
        low = z0+(z1-z0)*(j+.12)/nz
        high = z0+(z1-z0)*(j+.91)/nz
        for i in range(nx):
            t = (i+gap/2)/nx
            w = (i+1-gap/2)/nx
            color = colors[(j*29+i*7+i*j*3+j*j)%len(colors)]
            m.mesh(color, [(x+u*t,y+v*t,low), (x+u*w,y+v*w,low),
                           (x+u*w,y+v*w,high), (x+u*t,y+v*t,high)],
                   [(0,1,2),(0,2,3)])


def _beam(m, paint, a, b, d, z, h):
    dx,dy = b[0]-a[0], b[1]-a[1]
    m.box(paint, (a[0]+b[0])/2, (a[1]+b[1])/2, hypot(dx,dy), d,
          z,h,atan2(dy,dx))


def _snow(m):
    # The inner edge fills the precise cut in the water park's 39 m roof.
    a, b, c = (-44.31,2.25), (-14.72,39.85), (38.2,25.19)
    d, e, f = (31.6,-.43), (.77,2.70), (-9.25,-.47)
    g, h, i = (-23.37,-23.57), (-23.15,-34.99), (-10.61,-57.1)
    m.slab(BLUE,[a,i,h,g],.12,38.88)
    # The wings meet along b–f. Split the dogleg into convex roof tiles.
    for poly in [[a,g,f,b],[b,f,e],[b,e,d,c]]:
        m.slab(INK,poly,0,7.8)
        m.slab(GLASS,poly,7.77,57.9)
        m.slab(BASALT,poly,65.67,.65)
    # Folded corner, curtain walls and cool reflections on the northern faces.
    palette = (BLUE,'#396d84','#326883','#35667c',BLUE,'#75a6b8',GLASS)
    for p,q,n in ((b,a,10),(c,b,12),(g,f,5),(e,d,6)):
        _facade(m,p,q,8.4,61.5,n,14,palette,gap=.09)
        _facade(m,p,q,.45,7.5,n,1,(STEEL,BLUE,ICE,BLUE,STEEL),gap=.11)
        _beam(m,STEEL,p,q,.93,7.42,.47)
        _beam(m,ICE,p,q,.84,66.14,.5)
        for j in range(1,n,2):
            t = j/n
            m.box('#4f8195',p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,
                  .86,.86,7.95,57.5)
    for p,q in ((b,a),(c,b)):
        # The mirrored fractured band spans both sides of the outside corner.
        dx,dy = q[0]-p[0],q[1]-p[1]
        L = hypot(dx,dy)
        def v(t,z,s):
            return (p[0]+t*dx+s*dy/L,p[1]+t*dy-s*dx/L,z)
        for j in range(6):
            t,u = j/6,(j+1)/6
            t0 = v(t,8,.53)
            t1 = v(u,8,.53)
            top = v(u,15+4*(j%3),.46)
            mid = v(t+.105,11+5*(j%2),1.38)
            m.mesh([BLUE,STEEL,INK][j%3],[t0,t1,mid,top],[(0,1,2),(1,3,2)])
    # White triangular structural web over the glazed arrival canopy.
    w = type(m)()
    for j in range(3):
        x = 9.5*j
        w.box(BLUE,x,0,9.42,9.4,5.25,.69)
        w.box(WHITE,x,4.6,9.52,.62,5.19,1.)
        w.box(ICE,x-4.65,0,.55,9.7,5.13,.94)
        _beam(w,WHITE,(x-4.64,-4.5),(x+4.64,4.5),.4,5.88,.3)
        w.box(ICE,x-4.48,3.87,.58,.63,.04,5.26)
    _place(m,w,-.27,-7.,42.1)
    # The twin scarlet cantilevers project into the space between snow and water.
    # Draw in their own axes along the roof edge. One box ends before the other.
    w = type(m)()
    w.box(BLUE,0,0,5.8,24.1,1.5,64.4)
    for side in (-1,1):
        y = side*6.18
        end = 24.9 if side>0 else 20.3
        w.loft(ICE, [[(x, y+v, z) for x,v in ((-2,-4.8),(r,-4.8),(r,4.8),(-2,4.8))]
                     for z,r in ((.15,1.9),(33,3.5),(43,6.),(51,11.),(56,end-3.))], caps=True)
        for sign in (-1,1):
            w.mesh('#62b8ec',[(0,y+4.91*sign,1),(1.4,y+4.91*sign,55.5),
                               (end-4,y+4.91*sign,55.5)],[(0,1,2) if sign>0 else (2,1,0)])
        w.box(INK,end*.5,y,end,11.88,56.5,8.47)
        for z in (55.9,64.75):
            w.box('#e23848',end*.5,y,end+.55,12.25,z,1.02)
        for j in range(11):
            for sign in (-1,1):
                w.box('#f55354',end*j/10,y+sign*5.93,.74,.85,56.44,9.12)
        for j in range(-3,4):
            w.box('#e23848',end,y+1.8*j,.75,.66,56.4,9.25)
        for j in range(9):
            w.box('#af3040',end*(j+1)/10,y,.74,8.42,65.69,.39)
    _place(m,w,-.27,33.77,12.48)
    # Shallow roof plant wells are visible in the plan view.
    for x,y,az in ((-25,7,.9),(-13,21,.9),(3,22,-.27),(19,17.6,-.27)):
        m.box(INK,x,y,13.4,8.6,66.31,1.63,az)
        m.box(STEEL,x,y,12.,7.1,67.9,.5,az)
    for p,q in ((e,f),(f,g),(d,e),(g,a)):
        _beam(m,STEEL,p,q,.75,64.54,1.96)


def _holiday(m):
    # A sheltered courtyard on the south and a higher, glazed northeast corner.
    local = type(m)()
    stone = '#ded7bf'
    sage = '#6caa54'
    panes = (BLUE,GLASS,'#5b8291',BLUE,GLASS,WARM,BLUE,'#689ab0',GLASS)
    local.box(PALE,0,-7,92.,119.,0,.46)
    local.box('#84b58b',-2,-30.5,27.6,55.8,.45,.37)
    local.box('#d9cfad',-2.4,-30.3,4.2,56,.81,.19)
    for x,y,w,d,h in [(-28.9,-27.6,21.9,60.4,18.4),(25.8,-27,26.8,59.3,18.35),
                      (-19.2,23.1,41.05,42.7,18.5),(20.38,23.25,38.4,42.5,31.6)]:
        local.box(stone,x,y,w,d,.39,h-.39)
        local.box('#beb8a9',x,y,w+.54,d+.54,h,.89)
        local.box('#98a5a5',x,y,w-2.3,d-2.3,h+.85,.4)
        local.box(WHITE,x,y,w+.76,d+.76,h+.68,.31)
        local.box(STEEL,x,y,8.2,11,h+1.21,1.45)
        for j in (-1,0,1):
            local.box(ICE,x+2.51*j,y,1.69,9.9,h+2.61,.46)
    # North and east elevations have wider stone fins with thin light reveals.
    for a,b,n,f,h in [((1.29,44.48),(-39.72,44.48),12,4,18.48),
                       ((39.55,44.51),(1.3,44.51),10,7,31.6),
                       ((39.59,2.12),(39.59,44.49),11,7,31.6),
                       ((39.2,-56.4),(39.2,1.84),14,4,18.35),
                       ((-39.85,44.2),(-39.85,-57.77),23,4,18.4),
                       ((-17.95,-57.75),(-17.95,1.8),13,4,18.4),
                       ((12.4,1.84),(12.4,-56.4),13,4,18.35),
                       ((-39.8,-57.8),(-18.1,-57.8),5,4,18.4),
                       ((12.4,-56.66),(39.2,-56.66),6,4,18.35),
                       ((-17.8,1.74),(12.3,1.74),7,4,18.38),
                       ((1.17,44.39),(1.17,2.25),11,3,31.59),
                       ((1.3,1.98),(39.5,1.98),10,3,31.59)]:
        start = 19.5 if f==3 else 1.04
        _facade(local,a,b,start,h-.83,n,f,panes,edge=.33,gap=.27)
        if n in (12,10,11,14) and f!=3:
            for j in range(n):
                pos = j/n
                x = a[0]+(b[0]-a[0])*pos
                y = a[1]+(b[1]-a[1])*pos
                local.box(PALE,x,y,.88,1.15,.57,h-.51)
                if f==7:local.box(WARM,x+.49,y+.36,.17,.58,2.4,h-4.2)
    local.box(GLASS,36.3,41.1,8.3,8.7,1.3,26.65)
    for j in range(7):
        local.box(BLUE,36.3,41.1,8.68,9.2,1.29+j*3.93,.62)
    for j in range(3):
        local.box(STEEL,32.44+j*3.76,45.56,.32,.47,1.33,26.6)
        local.box(STEEL,40.44,37.16+j*3.95,.32,.47,1.33,26.6)
    # Cantilevered entrance addressing the park, glazed doors and green fascia.
    local.box(GLASS,-11,44.84,22.9,1.23,.5,7.56)
    for j in range(8):
        local.box(PALE,-21.51+j*3.,45.61,.41,.49,.45,7.66)
    local.box(BASALT,-11.4,50.23,24.7,11.67,4.67,1.06)
    local.box(PALE,-11.4,50.21,24.3,11.14,5.71,.27)
    for x in (-21.,-1.7):
        local.box(BASALT,x,54.26,.91,.91,.4,4.49)
    local.box(sage,-10.79,56.14,12.71,.45,4.71,1.73)
    local.box(sage,5.83,45.16,4.88,.78,27.4,4.14)
    local.box(sage,40.18,26.85,.76,3.56,3.48,27.85)
    for x in (-11.3,7.4):
        for y in (-48,-32,-15):
            local.lathe('#629769',x,y,[(1.74,.8),(3.21,3.83),(0,6.8)],6)
    _place(m,local,-.292)


def _regency(m):
    # The lakefront hotel straddles Ziduan Road. The glazed link passes over it.
    w = type(m)()
    chalk = '#bcae92'
    brass = '#cbad76'
    lights = ('#86aab6',BLUE,'#9bb5bd',WARM,'#91a9b0',BLUE,'#92a6a4',WARM,STEEL)
    # Three wings. Tall lake-facing rooms to the southwest, low blocks by the canal.
    for x,y,width,depth,n,f,base,h in [(-66.5,-32.8,67.6,23.4,16,7,10.7,40.6),
                                      (42.,31.1,63.6,20.,14,3,6.5,21.3),
                                      (93.1,4.5,21.,75.,17,3,6.5,21.48)]:
        x0,x1,y0,y1 = x-width/2,x+width/2,y-depth/2,y+depth/2
        w.box(GLASS,x,y,width-.81,depth-.73,.15,base)
        w.box(BASALT,x,y,width,depth,base,h-base)
        w.box(chalk,x,y,width+1,depth+1,h,1.47)
        w.box('#919995',x,y,width-2.,depth-2.,h+1.43,.37)
        w.box(brass,x,y,width+.66,depth+.66,base-.42,.94)
        edges = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for j,a in enumerate(edges):
            b = edges[(j+1)%4]
            count = n if (j%2==0)==(width>depth) else 5
            _facade(w,a,b,base+.12,h-.5,count,f,lights,gap=.17)
            _facade(w,a,b,.5,base-.27,count,1,(BLUE,STEEL,GLASS,'#cf975d'),gap=.1)
            if j%2==0 or f==3:
                for k in range(count):
                    t = k/count
                    xx,yy = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
                    # Open-backed triangular mullion, with the two visible faces only.
                    ax,ay = (b[0]-a[0])/(width if j%2==0 else depth), (b[1]-a[1])/(width if j%2==0 else depth)
                    w.loft(chalk if f==7 else brass,
                           [[(xx-.34*ax,yy-.34*ay,z),(xx+.58*ay,yy-.58*ax,z),
                             (xx+.34*ax,yy+.34*ay,z)] for z in (.54,h+.78)],close=False)
        for j in range(f):
            w.box(chalk,x,y,width+.53,depth+.53,base+(h-base)*j/f,.53)
        w.box(STEEL,x,y,min(15,width*.57),min(10,depth*.57),h+1.71,1.66)
    # The entrance court, second-floor bridge, and projecting cylindrical salon.
    for x,y,u,v,z,h in [(-64,-12,61.,18.5,.17,11.32),(8.5,-25.2,89.8,12.9,6.8,5.9),
                         (45.3,4.8,17.2,41.,.3,11.),(70.6,-23,31.,13.6,6.8,5.86),
                         (78.3,30.,13.,9.1,6.8,5.96)]:
        w.box(GLASS,x,y,u,v,z,h)
        w.box(chalk,x,y,u+.56,v+.6,z+h-.17,.72)
        w.box(brass,x,y,u+.36,v+.36,z,.67)
        _facade(w,(x-u/2,y-v/2),(x+u/2,y-v/2),z+.3,z+h-.23,
                max(2,round(u/3.1)),1,lights,gap=.08)
    for x in (-31, -7, 14, 29, 65, 75):
        w.box(BASALT,x,-30.5,1.12,1.18,.1,7.1)
    x,y = 45.3,-21.4
    w.lathe(GLASS,x,y,[(0,.1),(8.2,.1),(8.2,6.5),(19.9,6.5),
                       (19.9,19.14),(0,19.14)],24)
    for z in (6.56,12.6,18.38):
        w.lathe(brass,x,y,[(20.13,z),(20.13,z+.77)],24)
    for j in range(32):
        a = tau*j/32
        w.loft(chalk,[[(x+r*cos(a+t),y+r*sin(a+t),z)
                       for r,t in ((19.68,-.019),(20.73,0),(19.68,.019))]
                      for z in (6.62,19.83)],close=False)
    w.lathe('#86a595',x,y,[(0,19.17),(19.73,19.17),(19.73,19.48),(0,19.48)],24)
    w.lathe(BASALT,x+4,y,[(0,19.49),(12.8,19.49),(12.8,20.42),(0,20.42)],16)
    w.box(STEEL,x+5,y,12.5,9.7,20.39,1.14)
    _place(m,w,.435)


BUILDERS = [_snow, _holiday, _regency]
