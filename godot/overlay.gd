extends Control
const Places=preload("res://places.gd")
var DATA=Places.DATA
const INK=Color("183b48")
const LIGHT=Color("607783")
const SEA=Color("166765")
const BASE=Color("fffef8fa")
const LINE=Color("dce5df")
const SOFT=Color("e9f2ed")
const F=preload("res://art/Atlas.ttf")
const B=preload("res://art/AtlasBold.ttf")
var host
var hover=""
var track=Rect2()
var hits=[]
var reserved=[]
var w
var h
var phone
var small
var panel_extent=0.
var legend_on=true
var inset=22.

func area(x,y,dx,dy):return Rect2(round(x),round(y),round(dx),round(dy))
func mark(key,r):
    hits.append([key,r])
func hit(p):
    for i in range(hits.size()-1,-1,-1):
        if hits[i][1].has_point(p):return hits[i][0]
    return ""
func fillrect(r,c,rad=11):
    var style=StyleBoxFlat.new()
    style.bg_color=c
    style.set_corner_radius_all(rad)
    style.anti_aliasing=true
    draw_style_box(style,r)
func panel(r,rad=15,col=BASE,shadow=12):
    var style=StyleBoxFlat.new()
    style.bg_color=col
    style.set_corner_radius_all(rad)
    style.shadow_size=shadow
    style.shadow_offset=Vector2(0,4)
    style.shadow_color=Color(.015,.13,.18,.146)
    draw_style_box(style,r)
func dot(p,r,c):draw_circle(p,r,c,true,-1,true)
func ln(a,b,c=INK,t=1.6):draw_line(a,b,c,t,true)
func txt(x,y,s,sz=14,c=INK,bold=false,align=0):
    var f=B if bold else F
    var off=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
    if align!=0:x-=off if align==2 else off*.5
    draw_string(f,Vector2(round(x),round(y+(f.get_ascent(sz)-f.get_descent(sz))*.5)),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,c)
func linewrap(x,y,s,sz,width,leading,c=LIGHT):
    var line=""
    var row=0
    for ch in s:
        if (F.get_string_size(line+ch,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x>width and ch not in "，。、！？）") or ch=="\n":
            txt(x,y+row*leading,line,sz,c);row+=1;line=""
        if ch!="\n":line+=ch
    if line!="":txt(x,y+row*leading,line,sz,c)
    return row+1
func logo(p):
    dot(p,20,SEA)
    for r in [8,13.5]:
        for i in range(3):
            var a=i*TAU/3-1.53
            draw_arc(p,r,a+.12,a+2.,20,Color("d4f3e7"),1.6,true)
    dot(p,3.7,Color("fac470"))
func ring(p,r,c,t=1.55):draw_arc(p,r,0,TAU,34,c,t,true)
func chevron(p,dir,c=INK):
    ln(p+Vector2(-dir*2.5,-5),p+Vector2(dir*2.5,0),c,1.85)
    ln(p+Vector2(dir*2.5,0),p+Vector2(-dir*2.5,5),c,1.85)
func glyph(p,i,c=INK):
    match i:
        "mode0":
            for x in [-7,1]:
                for y in [-7,1]:fillrect(area(p.x+x,p.y+y,6,6),c,1)
        "mode1":
            ln(p+Vector2(-7,6),p+Vector2(6,-6),c,2)
            for off in [Vector2(-6,6),Vector2(6,-6)]:ring(p+off,2.6,c)
            ln(p+Vector2(-6,-5),p+Vector2(-1,0),c,2)
            ln(p+Vector2(1,0),p+Vector2(6,5),c,2)
        "mode2":
            for y in [-4,1,6]:
                var pts=[]
                for x in range(-8,9):pts.append(p+Vector2(x,y+sin(x*.44)*1.45))
                draw_polyline(PackedVector2Array(pts),c,1.6,true)
        "mode3":
            for a in [[-7,-1],[-2,-8],[4,-4]]:
                var r=area(p.x+a[0],p.y+a[1],4,7-a[1])
                fillrect(r,c,1)
        "plus","minus":
            ln(p+Vector2(-7,0),p+Vector2(7,0),c,2.)
            if i=="plus":ln(p+Vector2(0,-7),p+Vector2(0,7),c,2.)
        "pins":
            ring(p+Vector2(0,-2),6.7,c)
            dot(p+Vector2(0,-2),2.1,c)
            for d in [-1,1]:ln(p+Vector2(5*d,2.3),p+Vector2(0,9),c,1.6)
        "close","exit":
            for d in [-1,1]:ln(p+Vector2(-5,d*-5),p+Vector2(5,d*5),c,1.9)
        "reset":
            ring(p,6.7,c)
            dot(p,2.1,c)
            for d in [Vector2.LEFT,Vector2.RIGHT,Vector2.UP,Vector2.DOWN]:
                ln(p+d*5.5,p+d*10.,c)
        "info":
            ring(p,7.5,c)
            ln(p+Vector2(0,-.7),p+Vector2(0,4),c,1.8)
            dot(p+Vector2(0,-3.6),1.,c)
        "fold":
            for j in [-4,0,4]:ln(p+Vector2(-6,j),p+Vector2(6,j),c,1.65)
        "next":chevron(p,1,c)
        "prev":chevron(p,-1,c)
func tool(r,key,label="",active=false,ico=false,sz=14):
    var p=r.get_center()
    mark(key,r)
    if active or hover==key:fillrect(r,SEA if active else SOFT,8)
    var c=Color.WHITE if active else INK
    if label=="":glyph(p,key,c)
    else:
        if ico:glyph(Vector2(r.position.x+16,p.y),key,c)
        txt(p.x+(11 if ico else 0),p.y,label,sz,c,true,1)

func draw_heading():
    var x=inset;var y=inset
    var width=264 if not phone else min(359,w-x*2)
    if phone:
        var r=area(x,y,w-x*2,49)
        panel(r,13);mark("blank",r)
        dot(Vector2(x+21,y+24),12,SEA)
        ring(Vector2(x+21,y+24),8,Color("c4ebdd"))
        dot(Vector2(x+21,y+24),3,Color("ffd482"))
        txt(x+40,y+24,"临港",18,INK,true)
        var tw=min(88.,(w-157.)*.5)
        tool(area(x+87,y+7,tw,35),"core","滴水湖",not host.far_view and host.mode<4,false,13)
        tool(area(x+90+tw,y+7,tw,35),"wide","新城全景",host.far_view and host.mode<4,false,13)
        tool(area(w-x-43,y+6,38,37),"fold")
        return
    var r=area(x,y,width,123)
    panel(r,18);mark("blank",r)
    logo(Vector2(x+37,y+38))
    txt(x+71,y+28,"临港 · 南汇新城",22,INK,true)
    txt(x+72,y+51,"L I N G A N G    /    S H A N G H A I",10,SEA,true)
    fillrect(area(x+13,y+76,width-26,35),SOFT,10)
    tool(area(x+15,y+78,(width-30)/2.,31),"core","滴水湖核心区",not host.far_view and host.mode<4)
    tool(area(x+132,y+78,(width-30)/2.,31),"wide","新城全景",host.far_view and host.mode<4)

func layers():
    var count=7
    var bw=minf(99.,(w-330.)/count) if not phone else min((w-inset*2-10)/count,97.)
    var height=37 if not phone else 32
    var x=w-inset-bw*count-10 if not phone else (w-bw*count-10)*.5
    var y=inset if not phone else inset+57
    var r=area(x,y,bw*count+10,height+10)
    panel(r,13);mark("blank",r)
    for i in range(count):
        var s=["功能分区","交通骨架","蓝绿空间","城市地标","产业园","学校","游玩住宿"][i]
        if phone:s=["分区","交通","蓝绿","地标","产业园","学校","游玩"][i]
        tool(area(x+5+bw*i,y+5,bw,height),"mode"+str(i),s,host.mode==i,not phone and i<4 and bw>89,14 if not phone else 12)
    if host.mode in [4,5] and host.selected<0:
        var opts=["园区组团","企业厂区"] if host.mode==4 else ["高校","湖区中小学","周边学校"]
        var tw=82 if not phone else 73
        var wide=tw*opts.size()+8
        var oy=y+height+18
        var ox=w-inset-wide-64 if not phone else (w-wide)/2.-18
        if phone and w>640:
            # In landscape, use the free part of the heading beside the area switch.
            ox=w-inset-wide-55
            oy=inset+6
        var b=area(ox,oy,wide,37)
        panel(b,11)
        mark("blank",b)
        for i in range(opts.size()):
            tool(area(ox+4+i*tw,oy+4,tw,29),"group"+str(i),opts[i],host.group==i,false,12)

func list_panel():
    var x=inset;var y=inset+(111 if phone else 136)
    if phone and w<=640 and host.mode in [4,5] and h>590:y+=42
    var wide=host.far_view
    var ids=Places.ids(host.mode,wide,host.group)
    if host.folded:
        if not phone:
            var r=area(x,y,99,38)
            panel(r,11);tool(r,"fold","目录",false,true,14)
        return
    var section=["一核一带四区" if wide else "一环五片","主要交通走廊","河湖与绿地","城市地标","产业园与企业","学校与校区","游玩与住宿"][host.mode]
    var sub=["南汇新城规划结构" if wide else "滴水湖核心片区规划","轨道与城市干道","从湖心到海岸","点选进入近景","园区示意点" if host.group==0 else "企业厂区轮廓","校园轮廓 · 不代表学区","两座乐园  ·  五家酒店"][host.mode]
    var ht=min(39.,(h-y-201.)/ids.size())
    if phone:ht=min(38.,(h-y-154.)/ids.size())
    if ht<23.:
        ht=25.
    var width=264
    var ph=80.+ht*ids.size()+56.
    var r=area(x,y,width,ph)
    if phone and r.end.y>h-8:
        width=min(w-2*inset-46,530)
        ph=66.+ceil(ids.size()/2.)*30.+43.
        r=area(x,y,width,ph)
    panel(r);mark("blank",r)
    txt(x+19,y+26,section,20,INK,true)
    txt(x+20,y+51,sub,13,LIGHT)
    tool(area(x+width-47,y+11,34,32),"fold")
    var two=width>280
    for i in range(ids.size()):
        var idx=ids[i];var d=DATA[idx]
        var key="pin"+str(idx)
        var rr=area(x+10,y+73+ht*i,width-20,ht)
        if two:rr=area(x+8+(i%2)*(width/2.-8),y+62+floori(i/2.)*30,width/2.-9,30)
        mark(key,rr)
        var active=idx==host.selected
        if hover==key or active:fillrect(rr,SOFT,8)
        var p=rr.position+Vector2(15,rr.size.y*.5)
        if host.mode==1:
            ln(p-Vector2(8,0),p+Vector2(8,0),Color(d[4]),3.)
            dot(p,3.5,Color(d[4]));dot(p,1.55,BASE)
        else:fillrect(area(p.x-6,p.y-6,12,12),Color("d78244") if host.mode==6 and idx==33 else Color(d[4]),4)
        txt(p.x+17,p.y,d[0],13 if two else 15,SEA if active else INK,active)
        if not two:chevron(Vector2(rr.end.x-15,p.y),1,LIGHT if hover!=key else SEA)
    var cy=y+ph-27
    ln(Vector2(x+18,cy-23),Vector2(x+width-18,cy-23),LINE,1.)
    txt(x+20,cy,"规划补充体块",13,LIGHT)
    var q=Vector2(x+width-37,cy)
    mark("fill",area(x+10,cy-19,width-20,39))
    fillrect(area(q.x-17,q.y-9,34,18),SEA if host.fill else Color("abbcb8"),9)
    dot(q+Vector2(8 if host.fill else -8,0),6.6,Color.WHITE)

func details():
    var d=DATA[host.selected]
    var width=290 if not phone else min(375,w-inset*2)
    var x=inset;var y=inset+136
    var ph=244
    var size=14
    var leading=23
    if phone:
        x=(w-width)/2.;ph=184;size=13;leading=19
        y=h-inset-ph-22.
        if h<510.:x=inset;y=117;width=273;ph=190
    var r=area(x,y,width,ph)
    panel(r);mark("blank",r)
    fillrect(area(x+18,y+19,5,21),Color("d78244") if host.mode==6 and host.selected==33 else Color(d[4]),2)
    txt(x+32,y+29,d[0],18 if len(d[0])>8 else 20,INK,true)
    tool(area(x+width-44,y+11,34,34),"exit")
    var lines=linewrap(x+19,y+65,d[5],size,width-38,leading,INK)
    var bottom=y+ph-29
    if lines*leading+62<ph-47:ln(Vector2(x+17,bottom-24),Vector2(x+width-17,bottom-24),LINE,1)
    var ids=Places.ids(host.mode,host.far_view,host.group)
    var index=ids.find(host.selected)
    if host.mode==6:
        tool(area(x+12,bottom-17,77,34),"dusk","傍晚漫游",true,false,13)
    else:txt(x+20,bottom,"%02d  /  %02d"%[index+1,ids.size()],13,SEA,true)
    tool(area(x+width-94,bottom-17,34,34),"prev")
    tool(area(x+width-50,bottom-17,34,34),"next")
    tool(area(x+width-180,bottom-17,83,34),"exit","返回总览",false,false,13)

func controls():
    var x=w-inset-23
    var y=inset+100 if not phone else inset+137
    var compass=Vector2(x,y)
    if phone and h<470.:compass.x-=58
    var rect=Rect2(compass-Vector2(23,23),Vector2(46,46))
    panel(rect,23);mark("north",rect)
    var top=Vector2(0,-1.).rotated(host.rot)
    var left=top.rotated(-PI/2)
    draw_colored_polygon(PackedVector2Array([compass+left*5,compass-left*5,compass+top*11]),SEA)
    draw_colored_polygon(PackedVector2Array([compass+left*5,compass-left*5,compass-top*13]),Color("aec4bf"))
    var n=compass+top*15
    txt(n.x,n.y,"N",9,INK,true,1)
    var z=40. if phone else 43.
    y=y+36 if not phone or h>470 else y-22
    var r=area(x-22,y,44,z*5+8)
    panel(r,12);mark("blank",r)
    for i in range(5):
        var key=["plus","minus","top","reset","pins"][i]
        var rr=area(x-18,y+5+i*z,36,z-2)
        tool(rr,key,("3D" if host.overhead else "2D") if i==2 else "",i==4 and not host.pins)
        if i<4:ln(Vector2(x-11,rr.end.y+1),Vector2(x+11,rr.end.y+1),LINE,1.)
        if hover==key and not phone:
            var msg=["放大","缩小","返回立体" if host.overhead else "俯视","复位","显示标注" if not host.pins else "隐藏标注"][i]
            var wid=18+len(msg)*13
            fillrect(area(x-wid-31,rr.get_center().y-15,wid,30),INK,7)
            txt(x-wid/2.-31,rr.get_center().y,msg,13,Color.WHITE,false,1)
    if not phone and hover=="north":
        fillrect(area(x-96,compass.y-15,65,30),INK,7)
        txt(x-63,compass.y,"指北",13,Color.WHITE,false,1)

func footer():
    var m=inset
    var y=h-m-16
    if not phone:
        var help=area(m,y-19,113,38)
        panel(help,10);tool(help,"info","资料说明",false,true,13)
        panel(area(m+123,y-19,173,38),11)
        tool(area(m+126,y-16,95,32),"shot0","动态漫游",true,false,13)
        tool(area(m+222,y-16,70,32),"clockmap","日景" if host.city.time>18 else "夜景",false,false,13)
        if w>=1150:
            var rr=area(w/2.-161,y-19,322,38)
            panel(rr,12,Color("fffef8e8"),7)
            txt(w/2.,y,"拖动平移    ·    滚轮缩放    ·    右键旋转与俯仰",13,INK,false,1)
    else:
        y=h-16
        var r=area(m,y-13,58,25)
        panel(r,8);tool(r,"info","资料",false,true,11)
        panel(area(m+64,y-13,71,25),8);tool(area(m+64,y-13,71,25),"shot0","动态漫游",true,false,11)
        if w>=350:
            var c=area(m+141,y-13,45,25)
            panel(c,8);tool(c,"clockmap","日景" if host.city.time>18 else "夜景",false,false,11)
    var meter=host.view.y/host.span
    var dist=.01
    for val in [.025,.05,.1,.2,.5,1.,2.,5.,10.]:
        if val*meter<100.:dist=val
    var bar=meter*dist
    var x=w-inset
    var label=("%d m"%int(dist*1000)) if dist<1. else ("%d km"%int(dist))
    if not phone:
        var r=area(x-236,y-22,236,44)
        panel(r,9,Color("fffef8df"),6)
        mark("src3",r)
        txt(x-224,y-8,"规划示意  ·  非测绘图",11,INK)
        txt(x-224,y+8,"© OpenStreetMap",11,SEA)
        x-=14
        txt(x-bar*.5,y-6,label,12,INK,true,1)
        ln(Vector2(x-bar,y+8),Vector2(x,y+8),INK,1.55)
        for i in [0,1]:ln(Vector2(x-bar*i,y+4),Vector2(x-bar*i,y+9),INK,1.6)
    else:
        var full=w>=400
        var r=area(x-(171 if full else 128),y-13,171 if full else 128,25)
        panel(r,8,Color("fffef8ed"),5);mark("src3",r)
        txt(r.get_center().x,y,"规划示意 · © OpenStreetMap" if full else "© OpenStreetMap",11,INK,false,1)

func project(x,y,z=0.):
    return host.camera.unproject_position(Vector3(x,z,-y))/host.unit

func annotations():
    if not host.pins:return
    var wide=host.far_view
    var far=host.mode==0 and wide
    var icons=host.mode==3
    var arr=Places.ids(host.mode,wide,host.group)
    var selected=host.selected
    var lake=project(0,0)
    if selected<0 and host.mode!=2 and not wide and not icons and host.span<29 and (not phone or h/host.span>26):
        if lake.x>62 and lake.x<w-60 and lake.y>90 and lake.y<h-88:
            txt(lake.x,lake.y+5,"滴  水  湖",12 if phone else 17,Color.WHITE,true,1)
            if not phone:txt(lake.x,lake.y+26,"D I S H U I    L A K E",9,Color("e9ffff"),true,1)
    if selected>=0 and selected!=10:return
    var used=[]
    for i in range(arr.size()):
        var idx=arr[i]
        var d=DATA[idx]
        var key="pin"+str(idx)
        var p=project(d[1],d[2],.05 if icons else .01)
        if idx==10:p=project(-9.,-3.22)
        if idx==13 and not wide:p=project(-1.1,1.11)
        if idx==15 and not wide:p=project(-5.18,2.31)
        if idx==16 and wide:p=project(-2.55,0)
        if idx==14 and wide:p=project(-1.55,-6.4)
        if idx==21:p=project(-3.4,10.0)
        if idx==18 and wide:p=project(.68,2.17)
        if not Rect2(-2,0,w+4,h).has_point(p):continue
        var size=14 if not phone else 11
        var label=d[0]
        if host.mode==6 and phone:
            label={80:"耀雪冰雪世界",81:"海昌海洋公园",82:"皇冠假日",85:"海昌度假酒店",84:"临港凯悦",83:"滴水湖假日",33:"南岛洲际"}[idx]
        if idx==7 and phone:label="芦潮港保税区"
        if phone and idx==13:label="轨交 16 号线"
        if phone and idx==14:label="S2 · 东海大桥"
        var width=B.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x+(25 if phone else 36)
        var ht=26 if phone else 33
        var offset=Vector2(0,-49)
        if idx==3 or idx==10 or idx==14 or idx==19 or idx==33 or idx==36:offset.y=41
        if idx==0:offset=Vector2(13,-50)
        if idx==12:offset=Vector2(17,-45)
        if idx==16:offset=Vector2(-28,49)
        if idx==35:offset=Vector2(41,-56)
        if idx==37:offset=Vector2(-13,-63)
        if idx==31:offset=Vector2(-55,39)
        if idx==32:offset=Vector2(77,7)
        if idx==17:offset=Vector2(0,-26)
        if idx==7:offset=Vector2(16,-46)
        if idx in [40,43,48,49,60,69,75,77]:offset=Vector2(2,48)
        if idx in [41,47,62,66,67,70]:offset=Vector2(-24,-42)
        if idx in [44,46,63,73]:offset=Vector2(-38,-41)
        if idx in [45,50,64,72]:offset=Vector2(58,-35)
        if idx in [61,65,71,74]:offset=Vector2(69,34)
        if wide and icons:offset.x=[-30,-62,-28,15,15][i]
        if phone:
            offset*=.68
            if idx==5:offset.y=31
            if idx==4:offset=Vector2(-14,-42)
            if idx==0:offset=Vector2(-20,-40)
            if idx==2:offset=Vector2(-10,25)
            if idx==8:offset=Vector2(-12,22)
            if idx==12:offset=Vector2(0,45)
            if idx==7:offset=Vector2(0,-46)
            if idx==6:offset=Vector2(-12,-27)
            if idx in [43,49]:offset=Vector2(5,61)
            if idx in [44,46]:offset=Vector2(-11,-63)
            if w<=640 and idx in [46,47,48,49,50]:
                offset=[Vector2(-39,-57),Vector2(68,-55),Vector2(75,37),Vector2(-46,57),Vector2(11,94)][idx-46]
            if w<=640 and idx>=72 and idx<=77:
                offset=[Vector2(17,44),Vector2(-56,-58),Vector2(-6,-35),Vector2(-66,-34),Vector2(42,45),Vector2(4,59)][idx-72]
        if host.mode==6:
            offset={80:Vector2(93,-11),81:Vector2(86,28),82:Vector2(-41,-49),
                85:Vector2(105,-25),83:Vector2(-38,48),84:Vector2(5,-57),33:Vector2(-34,45)}[idx]
            if phone:offset={80:Vector2(64,-15),81:Vector2(52,29),82:Vector2(-22,-47),
                85:Vector2(93,-7),83:Vector2(-25,46),84:Vector2(-25,-58),33:Vector2(-30,36)}[idx]
        var chosen=Rect2()
        for delta in [Vector2.ZERO,Vector2(0,-34),Vector2(0,40),Vector2(-42,-30),Vector2(44,40),Vector2(-50,51),Vector2(56,-66),Vector2(-12,89)]:
            var a=p+offset+delta
            var x=clampf(a.x-width*.5,8,w-width-8)
            var y=clampf(a.y-ht*.5,119 if phone else 82,h-ht-59)
            var rr=area(x,y,width,ht)
            if rr.get_center().distance_to(p)>138:continue
            if host.mode in [4,5]:
                if phone and w<=640 and rr.position.y<164 and rr.end.x>w*.5-139 and rr.position.x<w*.5+102:continue
                if not phone and rr.position.y<120 and rr.end.x>w-365:continue
            if not phone and rr.position.x<inset+273 and rr.position.y<(180 if host.folded else 173+139+39*arr.size()):continue
            if rr.end.x>w-inset-51 and rr.position.y<388:continue
            var valid=true
            for other in used:
                if rr.grow(5).intersects(other):valid=false;break
            if valid:chosen=rr;break
        if not chosen.has_area():continue
        used.append(chosen);mark(key,chosen)
        var mid=chosen.get_center()
        var active=(key==hover or idx==selected)
        var color=Color("d78244") if host.mode==6 and idx==33 else Color(d[4])
        var leader=mid.lerp(p,.005)
        ln(p,leader,Color("fffef8f2"),3.1)
        ln(p,leader,INK,1.15)
        dot(p,5.,Color.WHITE);dot(p,3.3,color.darkened(.20))
        panel(chosen,8,SEA if active else Color("fffef9fc"),7)
        var q=chosen.position+Vector2(13 if phone else 17,ht/2.)
        dot(q,4. if phone else 5.4,color)
        txt(q.x+(8 if phone else 11),q.y,label,size,Color.WHITE if active else INK,true)

func modal():
    hits=[]
    draw_rect(Rect2(0,0,w,h),Color(.018,.108,.133,.42))
    mark("close",Rect2(0,0,w,h))
    var width=min(504,w-28)
    var ph=min(448,h-26)
    var x=(w-width)*.5;var y=(h-ph)*.5
    var r=area(x,y,width,ph)
    panel(r,17);mark("blank",r)
    txt(x+22,y+32,"关于这座沙盘",21,INK,true)
    tool(area(r.end.x-49,y+14,36,36),"close")
    var brief="范围为上海临港新片区主城区南汇新城，聚焦滴水湖核心片区。色块概括规划功能，界线和建筑高度均作示意。道路、水面与部分建筑取自开放地图，卫星影像仅供核对。园区点位供定位，校园轮廓不代表招生学区。车船及列车均为模拟。"
    var low=h<442.
    if low:brief="规划示意，范围为南汇新城。地物、功能界线和建筑高度作了简化。"
    var count=linewrap(x+22,y+68,brief,13,width-48,21,INK)
    var yy=y+80+count*21
    if not low:
        var tip="单指平移，双指缩放或旋转。点按地图标签可进入片区。" if phone else "滚轮缩放，左键平移，右键旋转和俯仰。空格切换俯视，R 复位。"
        yy+=linewrap(x+22,yy,tip,13,width-48,20,SEA)*20+10
    var step=min(39.,(y+ph-yy-14)/5.)
    for i in range(5):
        var key="src"+str(i+1)
        var a=area(x+15,yy+step*i,width-30,step-1)
        if hover==key:fillrect(a,SOFT,7)
        mark(key,a)
        txt(x+22,a.get_center().y,["滴水湖核心片区单元规划（2022—2035年）","南汇新城“十四五”规划建设行动方案","© OpenStreetMap contributors  ·  ODbL","Copernicus Sentinel-2  ·  2026.11.30","园区、学校与游玩住宿资料"][i],12 if phone else 14,SEA,true)
        chevron(Vector2(r.end.x-30,a.get_center().y),1,SEA)

func _draw():
    if host==null:return
    hits.clear()
    w=host.view.x;h=host.view.y;phone=host.handheld;small=host.compact
    inset=12 if phone else 22
    if host.city.orbital:
        theater()
        return
    if host.mode in [4,5]:footprints()
    annotations()
    draw_heading()
    layers()
    if host.selected<0:list_panel()
    else:details()
    controls()
    footer()
    if host.info:modal()

# Dusk viewer. Keep all controls in logical pixels, including on high density touch screens.
const NIGHTBAR=Color("11202eed")
const IVORY=Color("fff7df")
const GILT=Color("ffcb88")
const DIM=Color("c6d4dc")
func choice(r,key,text,active=false,sz=14):
    mark(key,r)
    if active or key==hover:fillrect(r,GILT if active else Color("ffffff24"),8)
    txt(r.get_center().x,r.get_center().y,text,sz,INK if active else Color.WHITE,true,1)

func theater():
    var city=host.city
    var cx=w*.5
    var minimal=host.minimal
    var pad=13 if phone else 24
    var pos=Vector2(w-pad-19,pad+19)
    var clear=Rect2(pos-Vector2(19,19),Vector2(38,38))
    var slim=h<492
    mark("minimal",clear)
    fillrect(clear,Color("0a192867") if minimal else NIGHTBAR,11)
    var a=5 if minimal else 9
    for dx in [-1,1]:
        for dy in [-1,1]:
            var b=pos+Vector2(dx*a,dy*a)
            var change=6 if minimal else -6
            ln(b,b+Vector2(dx*change,0),Color.WHITE,1.5)
            ln(b,b+Vector2(0,dy*change),Color.WHITE,1.5)
    if minimal:return
    var point=Vector2(pad+18,pad+18)
    if not phone:
        panel(area(pad,pad,238,58),14,NIGHTBAR,7)
        point+=Vector2(11,11)
        for j in [10.,16.]:
            for i in range(3):
                var t=i*TAU/3-1.54
                draw_arc(point,j,t+.10,t+2.,22,IVORY,1.45,true)
        dot(point,4.,GILT)
        txt(pad+58,pad+20,"临港 · 南汇新城",20,IVORY,true)
        txt(pad+59,pad+41,"L I N G A N G    /    S H A N G H A I",10,GILT,true)
    else:
        fillrect(area(pad,pad,65,38),NIGHTBAR,12)
        txt(pad+32,pad+18,"临港",17,IVORY,true,1)
    var menu_w=minf(64.,(w-147.)/4.) if phone else 90.
    var right=w-pad-46.
    var menu=area(right-4*menu_w-6,pad,4*menu_w+6,39)
    panel(menu,11,NIGHTBAR,7)
    for j in range(4):
        var titles=["游玩住宿","产业园","学校","规划沙盘"]
        if menu_w<54:titles=["游玩","产业园","学校","沙盘"]
        choice(area(menu.position.x+3+j*menu_w,pad+3,menu_w,33),["weekend","parks","schools","map"][j],titles[j],false,12 if phone else 14)
    var mw=minf(720,w-2*pad)
    var shortbar=mw<600.
    var hh=137 if shortbar else 103
    var y=h-hh-(27 if phone else 35)
    var start=cx-mw*.5
    var r=area(start,y,mw,hh)
    panel(r,16,NIGHTBAR,12)
    mark("blank",r)
    if city.tour_id>=0:
        var step_w=52 if shortbar else 80
        var back_w=51 if shortbar else 91
        choice(area(start+7,y+7,back_w,35),"tourback","地图" if shortbar else "返回地图",true,13)
        choice(area(start+mw-7-step_w*2,y+7,step_w,35),"tourprev","上一站",false,13)
        choice(area(start+mw-7-step_w,y+7,step_w,35),"tournext","下一站",false,13)
        txt(cx+(back_w-2*step_w)*.5,y+24,DATA[city.tour_id][0],13 if shortbar else 16,IVORY,true,1)
    else:
        var cam_width=(mw-14)/5.
        for j in range(5):
            var name_str=city.TITLES[j]
            if shortbar:name_str=["滴水湖","环湖车流","16 号线","东海大桥","货轮"][j]
            elif j==1:name_str="环湖车流"
            choice(area(start+7+j*cam_width,y+7,cam_width-1,35),"shot"+str(j),name_str,city.shot==j,12 if shortbar else 15)
    ln(Vector2(start+13,y+50),Vector2(start+mw-13,y+50),Color("ffffff25"),1.)
    var cy=y+76
    var play=Vector2(start+28,cy)
    dot(play,16,GILT if hover=="clock" else IVORY)
    mark("clock",Rect2(play-Vector2(20,20),Vector2(40,40)))
    if city.flowing:
        for dx in [-4,1]:fillrect(area(play.x+dx,play.y-6,3,12),INK,1)
    else:draw_colored_polygon(PackedVector2Array([play+Vector2(-4,-7),play+Vector2(7,0),play+Vector2(-4,7)]),INK)
    var clock="%02d:%02d"%[int(city.time),int(city.time*60.)%60]
    txt(start+54,cy,clock,18,IVORY,true)
    var sw=44.
    var slot=50. if not shortbar else (mw-14)/4.
    var rate_x=start+mw-54
    var left=start+121.
    var limit=rate_x-(0. if shortbar else slot*4.+8)-7.
    track=area(left,cy-15,limit-left,30)
    mark("timebar",track)
    var track_cols=["4d629a","8c83b9","f6b47c","9dbcc6","91d5e3","f2c280","ff8664","625784","485481"]
    for j in range(8):
        var a0=lerpf(left,limit,j/8.)
        var a1=lerpf(left,limit,(j+1)/8.)
        for k in range(5):
            var x=lerpf(a0,a1,k/5.)
            fillrect(area(x,cy-2,(a1-a0)/5.+1,4),Color(track_cols[j]).lerp(Color(track_cols[j+1]),k/5.),0)
    for j in range(5):dot(Vector2(lerpf(left,limit,j/4.),cy),2.25,Color.WHITE)
    var cursor=Vector2(lerpf(left,limit,city.time/24.),cy)
    dot(cursor,7,Color("1b2639"));dot(cursor,5,IVORY)
    choice(area(rate_x,cy-16,sw,32),"rate",str(int(city.speed))+"×",false,14)
    for j in range(4):
        var value=[6.32,12.,17.63,21.][j]
        var label=["清晨","白昼","傍晚","夜晚"][j]
        var x=(start+7 if shortbar else limit+7)+j*slot
        choice(area(x,y+96 if shortbar else cy-16,slot,32),"hour"+str(value),label,not city.flowing and abs(city.time-value)<.001,13)
    if not slim:
        var hint="拖动旋转   ·   滚轮缩放   ·   拖动时间轴可停留在任意时刻"
        if phone:hint="单指旋转   ·   双指缩放   ·   拖动时间轴定格光线"
        if city.shot==2:hint="16 号线地下段抬升展示   ·   车次和速度为模拟"
        if city.shot==3:hint="东海大桥临港段   ·   车流为模拟"
        var wide_hint=minf(mw,B.get_string_size(hint,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x+32.)
        fillrect(area(cx-wide_hint/2.,y-32,wide_hint,24),Color("101e2bc7"),8)
        txt(cx,y-20,hint,12,IVORY,false,1)
    if not phone:
        var note=area(w-201,h-28,188,22)
        fillrect(note,Color("0e1c2db3"),6)
        txt(note.get_center().x,h-17,"沙盘模拟  ·  © OpenStreetMap",11,IVORY,false,1)
        mark("src3",note)
    else:
        var note=area(cx-94,h-24,188,20)
        fillrect(note,Color("0e1c2db3"),5)
        txt(cx,h-14,"沙盘模拟  ·  © OpenStreetMap",11,IVORY,false,1)
        mark("src3",note)

func footprints():
    var shapes=Places.Schools.SHAPES if host.mode==5 else Places.Parks.SHAPES
    var ids=Places.ids(host.mode,host.far_view,host.group)
    for idx in ids:
        if host.selected>=0 and host.selected!=idx:continue
        var d=DATA[idx]
        var c=Color(d[4])
        var path=PackedVector2Array()
        if shapes.has(idx):
            for xy in shapes[idx]:path.append(project(xy.x,xy.y))
            draw_colored_polygon(path,Color(c,.28))
            path.append(path[0])
            draw_polyline(path,Color("ffffffd2"),4.,true)
            draw_polyline(path,c,2.3,true)
        else:
            var p=project(d[1],d[2])
            dot(p,16,Color(c,.28))
            ring(p,14,Color.WHITE,2.3)
            ring(p,16,c,1.5)
            dot(p,5,c)

