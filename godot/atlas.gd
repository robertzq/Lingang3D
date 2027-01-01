extends Node3D
const PAINT = preload("res://model.gdshader")
const OCEAN = preload("res://coast.gdshader")
var camera: Camera3D
var sun: DirectionalLight3D
var items=[]
var district_faces={}
var screen=Vector2(1440,900)
var center=Vector2(-.85,.17)
var span=7.6
var rot=-.19
var elev=deg_to_rad(53.)
var mode=0
var far_view=false
var selected=-1
var fill=true
var pins=true
var overhead=false
var city
var scrubbing=false
var minimal=false
var group=0
var saved_hour=17.63
var saved_flow=true

func _ready():
    camera=Camera3D.new()
    add_child(camera)
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.near=.1
    camera.far=165.
    camera.current=true
    var world=Environment.new()
    world.background_mode=Environment.BG_COLOR
    world.background_color=Color("a9d9de")
    world.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    world.ambient_light_color=Color("d8e9ff")
    world.ambient_light_energy=.416
    camera.environment=world
    sun=DirectionalLight3D.new()
    sun.light_color=Color("fffaee")
    sun.light_energy=.281
    sun.rotation_degrees=Vector3(-44.,-47.,0.)
    sun.shadow_enabled=true
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
    sun.directional_shadow_max_distance=90
    sun.shadow_normal_bias=.65
    sun.shadow_bias=.023
    sun.shadow_opacity=.85
    add_child(sun)
    var ocean=MeshInstance3D.new()
    ocean.mesh=PlaneMesh.new()
    ocean.mesh.size=Vector2(340,340)
    ocean.position.y=-.03
    ocean.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var sea=ShaderMaterial.new()
    sea.shader=OCEAN
    ocean.material_override=sea
    add_child(ocean)
    for n in $Model.find_children("*","MeshInstance3D",true,false):
        var name_str=String(n.name)
        var cat=0
        var id=-1
        if name_str.begins_with("City") or name_str.begins_with("Mass") or name_str.begins_with("Icon"): cat=1
        if name_str.begins_with("District"):cat=2
        if name_str=="Water":cat=3
        if name_str in ["Park","Grove","Bank","Meadow"]:cat=4
        if name_str in ["Street","Avenue"]:cat=5
        if name_str.begins_with("Route"):cat=6
        if name_str.contains("_"): id=int(name_str.get_slice("_",1))
        var paint=ShaderMaterial.new()
        paint.shader=PAINT
        paint.set_shader_parameter("category",cat)
        if name_str in ["Icon8","Icon9"]:
            paint.set_shader_parameter("attraction",true)
        n.material_override=paint
        if cat!=1 and name_str not in ["Grove","Sail","Port_11","Bridge"]:
            n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        items.append([n,name_str,cat,id,paint])
        if cat==2 and id<10:
            var points=PackedVector2Array()
            for vert in n.mesh.get_faces():
                var v=n.global_transform*vert
                points.append(Vector2(v.x,-v.z))
            district_faces[id]=points
    print("Lingang | loaded ",items.size()," model layers")
    hud=preload("res://overlay.gd").new()
    var layer=CanvasLayer.new()
    add_child(layer)
    layer.add_child(hud)
    hud.host=self
    hud.mouse_filter=Control.MOUSE_FILTER_IGNORE
    hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    city=preload("res://city.gd").new()
    add_child(city)
    city.setup(self,sea)
    screen=get_viewport().get_visible_rect().size
    resize_view()
    refresh()
    aim()
    if OS.has_feature("web"):
        var slug=JavaScriptBridge.eval("new URL(location.href).searchParams.get('place') || ''",true)
        var target=Places.SLUGS.find_key(slug.trim_suffix("-dusk"))
        if target!=null:
            act("weekend")
            if target>=0:visit(target)
            snap_now()
            if target>=0 and slug.ends_with("-dusk"):act("dusk")

var shared_place=""
func update_link():
    if not OS.has_feature("web"):return
    var slug=Places.SLUGS.get(selected,"") if mode==6 and not city.orbital else ""
    if city.tour_id>=0:slug=Places.SLUGS[city.tour_id]+"-dusk"
    if shared_place==slug:return
    shared_place=slug
    # Only fixed slug constants enter this expression. Keep unrelated query parameters.
    JavaScriptBridge.eval("(()=>{const u=new URL(location.href);const v='%s';if(v)u.searchParams.set('place',v);else u.searchParams.delete('place');history.replaceState(history.state,'',u.href)})()"%slug,true)

func refresh():
    update_link()
    for p in items:
        var tag=p[1]
        p[0].visible=true
        if tag.begins_with("Seam"):p[0].visible=mode==0 and not city.orbital
        if tag=="Sail":p[0].visible=false
        if tag.begins_with("Mass"):p[0].visible=fill
        if tag=="Corridor":p[0].visible=mode==0 and far_view and selected in [-1,10]
        if p[2]==6:p[0].visible=mode==1 and not city.orbital
        if city.orbital and tag=="Corridor":p[0].visible=false
        p[4].set_shader_parameter("style",mode)
        var focus=0.
        if selected>=0 and selected!=10 and mode==0 and p[3]>=0:
            focus=1. if (p[3]==selected or selected==12 and p[3]<6) else -1.
        p[4].set_shader_parameter("emphasis",focus)

func aim():
    if city and city.orbital:
        city.place()
        return
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.near=.1
    camera.far=165.
    sun.directional_shadow_max_distance=90
    camera.size=span
    var tgt=Vector3(center.x,0.,-center.y)
    camera.position=tgt+Vector3(sin(rot)*cos(elev),sin(elev),cos(rot)*cos(elev))*65.
    camera.look_at(tgt,Vector3.UP)
    sun.shadow_opacity=clampf(1.04-span*.025,.38,.85)

func _process(_dt):
    var dims=get_viewport().get_visible_rect().size
    if dims!=screen and dims.x>2 and dims.y>2:
        screen=dims
        resize_view()
    if city:city.tick(_dt)
    if not city.orbital:update_view(_dt)
    if DisplayServer.get_name()!="headless" and OS.get_cmdline_user_args().has("capture") and Engine.get_frames_drawn()>10:
        get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../checks/native.png"))
        get_tree().quit()

const Places=preload("res://places.gd")
var hud
var goal=Vector2.ZERO
var scale_goal=7.0
var spin_goal=-.19
var tilt_goal=deg_to_rad(53)
var handheld=false
var compact=false
var unit=1.
var view=Vector2.ZERO
var info=false
var folded=false
var drag=false
var orbit=false
var dragged=false
var last=Vector2.ZERO
var origin=Vector2.ZERO
var pressed=""
var touch={}
var prev_touch=0
var pinching=false

func resize_view():
    var ratio=1.
    if OS.has_feature("web"):
        ratio=clampf(float(JavaScriptBridge.eval("window.devicePixelRatio || 1",true)),1.,4.)
    unit=clampf(minf(screen.x/1280.,screen.y/810.),.88*ratio,1.35*ratio)
    var phys=screen/ratio
    handheld=phys.x<750. or phys.y<515. or phys.x<phys.y*1.02
    compact=handheld or phys.y<680.
    if handheld:unit=clampf(min(phys.x/386.,phys.y/690.),.8,1.13)*ratio
    view=screen/unit
    hud.scale=Vector2.ONE*unit
    folded=compact
    if selected<0:home()
    else:visit(selected)
    snap_now()

func snap_now():
    center=goal
    span=scale_goal
    rot=spin_goal
    elev=tilt_goal
    aim()
    hud.queue_redraw()

# Frame the subject in the visible area between the cards and compass. Zoom
# scales with available space, including portrait phones and landscape phones.
func frame_weekend(idx):
    var overview=idx<0
    var target=Vector2(-1.95,.80)
    var width=4.72
    var height=4.57 if overhead else 3.93
    var z=0.
    spin_goal=0.
    tilt_goal=deg_to_rad(89.92 if overhead else 54.)
    if not overview:
        var d=Places.DATA[idx]
        var shot=Places.VIEWS[idx]
        target=Vector2(d[1]+shot[3],d[2]+shot[4])
        width=.57 if idx==33 else d[3]
        height=width*(.93 if overhead else .64)
        spin_goal=deg_to_rad(0. if overhead else shot[0])
        tilt_goal=deg_to_rad(89.92 if overhead else shot[1])
        z=shot[2]
    var side_card=not handheld or view.y<510.
    var left=312. if side_card and not (overview and folded) else 0.
    var right=69. if side_card else 0.
    var top=86. if not handheld else 118.
    var bottom=74. if not handheld else (44. if overview or side_card else 230.)
    var region=Vector2(maxf(view.x-left-right,220.),maxf(view.y-top-bottom,170.))
    scale_goal=maxf(width/region.x,height/region.y)*view.y
    var bias=Vector2((right-left)*.5,(bottom-top)*.5)
    bias.y-=z*cos(tilt_goal)*view.y/scale_goal
    goal=target+world_delta(bias*unit,scale_goal,spin_goal,tilt_goal)

func home():
    selected=-1
    var aspect=screen.aspect()
    if mode==6:
        frame_weekend(-1)
    elif mode==5 and group<2 and not far_view:
        spin_goal=0.
        tilt_goal=deg_to_rad(89.92 if overhead else 57.)
        goal=Vector2(-3.9 if not handheld else -3.16,-1.) if group==0 else Vector2(-1.67 if not handheld else -.84,.42)
        scale_goal=maxf((8.9 if not handheld else 6.9)/aspect,(7.65 if overhead else 6.72))
        if handheld:goal.y+=(1.15 if aspect>1.55 and group==1 else .71)
    elif far_view:
        spin_goal=0.
        tilt_goal=deg_to_rad(89.92 if overhead else 53.)
        scale_goal=max(30.3/aspect,(22.8 if overhead else 18.7))
        goal=Vector2(-9.58,1.92)
        if not compact and not folded:
            scale_goal=max(scale_goal,36.5/aspect)
            goal.x=-12.48
        if handheld and aspect<.9:goal.y+=2.4
    else:
        spin_goal=0. if overhead else -.19
        tilt_goal=deg_to_rad(89.92 if overhead else 51.5)
        scale_goal=max((10.1 if handheld else 11.85)/aspect,(10.85 if overhead else 7.9))
        goal=Vector2(-.72 if handheld else -1.04,.38)
        if mode==1:
            scale_goal=max(13.0/aspect,12.9 if overhead else 10.4)
            goal=Vector2(-1.65,.0)
        if handheld and aspect<.9:goal.y=.8
    refresh()
    hud.queue_redraw()

func visit(idx):
    if not idx in Places.ids(mode,far_view,group):return
    selected=idx
    var entry=Places.DATA[idx]
    if mode==6:
        frame_weekend(idx)
    elif idx==10:
        home()
        selected=idx
    else:
        var aspect=screen.aspect()
        scale_goal=entry[3]/clampf(aspect,.76,1.34)
        if overhead:scale_goal*=1.16
        if idx==12:scale_goal=max(7.8,10.2/aspect)
        goal=Vector2(entry[1],entry[2])
        spin_goal=0. if overhead else (-.48 if idx>=30 else -.18)
        tilt_goal=deg_to_rad(89.92 if overhead else (32. if idx>=30 else 48.))
        if not handheld or screen.aspect()>1.55:
            goal.x-=scale_goal*.115
            goal.y-=scale_goal*.02
            if idx>=30 and idx<40:goal.y+=.073
        else:
            goal.y-=scale_goal*.106
        if idx==37:goal.y+=.156
        if idx>=40:
            spin_goal=0.
            tilt_goal=deg_to_rad(89.92 if overhead else 56.)
            if handheld:
                scale_goal=entry[3]/minf(1.,screen.aspect())
                if aspect<=1.55:goal.y=entry[2]-scale_goal*.080
    folded=handheld
    refresh()
    hud.queue_redraw()

func show_map():
    if city.tour_id<0:
        saved_flow=city.flowing
        saved_hour=city.time
    city.tour_id=-1
    city.flowing=false
    city.daylight(12.)
    city.orbital=false
    city.dirty=true
    city.place()
    minimal=false
    mode=0
    far_view=false
    folded=compact
    overhead=false
    home()
    snap_now()

func act(key):
    if key=="dusk" and selected in Places.WEEKEND:
        var idx=selected
        selected=-1
        city.daylight(17.63)
        city.flowing=false
        city.tour(idx)
    elif key=="tourback":
        var idx=city.tour_id
        show_map()
        act("mode6")
        visit(idx)
        snap_now()
    elif key in ["tourprev","tournext"]:
        var i=Places.WEEKEND.find(city.tour_id)
        var step=1 if key=="tournext" else -1
        city.tour(Places.WEEKEND[posmod(i+step,Places.WEEKEND.size())])
    elif key=="map":show_map()
    elif key in ["parks","schools","weekend"]:
        show_map()
        act({"parks":"mode4","schools":"mode5","weekend":"mode6"}[key])
    elif key=="clockmap":
        city.daylight(12. if city.time>18. else 20.)
    elif key.begins_with("group"):
        group=int(key.substr(5))
        far_view=(mode==4 or group==2)
        if handheld:folded=true
        home()
    elif key.begins_with("shot"):
        if not city.orbital or city.tour_id>=0:
            city.daylight(saved_hour)
            city.flowing=saved_flow
        minimal=false
        selected=-1
        city.frame(int(key.substr(4)))
        update_link()
    elif key.begins_with("hour"):
        city.daylight(float(key.substr(4)))
        city.flowing=false
    elif key=="clock":city.flowing=not city.flowing
    elif key=="rate":city.speed=4. if city.speed==1. else (12. if city.speed==4. else 1.)
    elif key=="minimal":minimal=not minimal
    elif key.begins_with("pin"):
        visit(int(key.substr(3)))
    elif key.begins_with("mode"):
        var old=mode
        mode=int(key.substr(4))
        group=0
        if mode==4:far_view=true
        elif mode>=5 or old>=4:far_view=false
        if mode==6:pins=true
        if handheld:folded=true
        home()
    else:
        match key:
            "core","wide":
                far_view=key=="wide"
                if mode>=4:mode=0;group=0
                home()
            "plus":zoom_at(.74,screen*.5)
            "minus":zoom_at(1.35135,screen*.5)
            "reset":overhead=false; home()
            "top":
                overhead=!overhead
                tilt_goal=deg_to_rad(89.92 if overhead else 51.5)
                if overhead:spin_goal=0.
                if mode==6:frame_weekend(selected)
                elif selected<0 and goal.distance_to(center)<.01 and span>7.2:home()
            "north":spin_goal=0.
            "pins":pins=!pins
            "fill":fill=!fill;refresh()
            "fold":
                if selected>=0:
                    folded=false
                    home()
                else:
                    folded=!folded
                    if mode==6:frame_weekend(-1)
            "exit":home()
            "next","prev":
                var a=Places.ids(mode,far_view,group)
                var i=a.find(selected)
                visit(a[posmod(i+(1 if key=="next" else -1),a.size())])
            "info","close":info=!info
            "blank":pass
            "src1":OS.shell_open("https://ghzyj.sh.gov.cn/ghjh/20230309/38085a7e83a848dd8c3d3cd23ce662be.html")
            "src2":OS.shell_open("https://ghzyj.sh.gov.cn/pd/20210416/a85f74b3614848d88375de3adfa914b4.html")
            "src3":OS.shell_open("https://www.openstreetmap.org/copyright")
            "src4":OS.shell_open("https://registry.opendata.aws/sentinel-2-l2a-cogs/")
            "src5":OS.shell_open("https://www.rbthusky.cn/lingang/licenses.html")
    hud.queue_redraw()

func update_view(dt):
    if center.distance_to(goal)<.00008 and abs(span-scale_goal)<.0001 and abs(rot-spin_goal)<.00008 and abs(elev-tilt_goal)<.00008:return
    var t=1.-exp(-minf(dt,.1)*9.4)
    center=center.lerp(goal,t)
    span=lerpf(span,scale_goal,t)
    rot=lerpf(rot,spin_goal,t)
    elev=lerpf(elev,tilt_goal,t)
    aim()
    hud.queue_redraw()

func world_delta(delta,z,r,angle):
    return Vector2(delta.x,-delta.y/sin(angle)).rotated(r)*z/screen.y

func zoom_at(factor,at):
    if city.orbital:
        city.zoom=clampf(city.zoom*factor,.50,2.6)
        city.place()
        return
    var amount=clampf(scale_goal*factor,.16 if mode==6 else .34,maxf(34.,33./screen.aspect()))
    goal+=world_delta(at-screen*.5,scale_goal-amount,spin_goal,tilt_goal)
    scale_goal=amount
    limit_center()
func limit_center():
    goal.x=clampf(goal.x,-23.,4.)
    goal.y=clampf(goal.y,-8.,12.)

func begin(pos,spin):
    last=pos
    origin=pos
    pressed=hud.hit(pos/unit)
    scrubbing=pressed=="timebar"
    if scrubbing:seek(pos)
    orbit=spin
    drag=pressed.is_empty() and not info
    dragged=false

func seek(pos):
    city.flowing=false
    city.daylight(clampf((pos.x/unit-hud.track.position.x)/hud.track.size.x,0.,.99999)*24.)

func move_pointer(pos):
    if scrubbing:seek(pos)
    if pos.distance_to(origin)>4.*unit:dragged=true
    if drag and dragged:
        var d=pos-last
        if city.orbital:
            city.az-=d.x*.004/unit
            city.tilt=clampf(city.tilt+d.y*.003/unit,.084,1.38)
            city.place()
        elif orbit:
            spin_goal-=d.x*.007/unit
            tilt_goal=clampf(tilt_goal+d.y*.006/unit,.38,1.568)
            overhead=tilt_goal>1.45
        else:
            goal-=world_delta(d,scale_goal,spin_goal,tilt_goal)
            limit_center()
    last=pos
func end(pos):
    scrubbing=false
    if not dragged and pressed!="" and pressed==hud.hit(pos/unit):act(pressed)
    elif not dragged and pressed=="" and drag and not city.orbital and not orbit and origin.distance_to(pos)<6.*unit and not info:
        pick_model(pos)
    drag=false
    pressed=""

func pick_model(pos):
    var pt=center+world_delta(pos-screen*.5,span,rot,elev)
    if mode==0:
        if pt.length()<1.27:
            visit(12 if far_view else 0)
            return
        for idx in district_faces:
            var arr=district_faces[idx]
            for k in range(0,arr.size(),3):
                var a=arr[k]-pt
                var b=arr[k+1]-pt
                var c=arr[k+2]-pt
                var s0=a.cross(b)
                var s1=b.cross(c)
                var s2=c.cross(a)
                if (s0>0 and s1>0 and s2>0) or (s0<0 and s1<0 and s2<0):
                    if idx<6 and far_view:visit(12)
                    elif idx<6 or far_view:visit(idx)
                    return
    elif mode==6:
        # The two park hotels are nested in the larger attractions.
        for idx in [82,85,83,84,33,80,81]:
            var d=Places.DATA[idx]
            var radius={80:.273,81:.423,33:.155}.get(idx,.088)
            if pt.distance_to(Vector2(d[1],d[2]))<radius:
                visit(idx)
                return
    elif mode>=4:
        var shapes=Places.Schools.SHAPES if mode==5 else Places.Parks.SHAPES
        for idx in Places.ids(mode,far_view,group):
            var d=Places.DATA[idx]
            if shapes.has(idx) and Geometry2D.is_point_in_polygon(pt,PackedVector2Array(shapes[idx])):
                visit(idx)
                return
            if pt.distance_to(Vector2(d[1],d[2]))<span*.027:
                visit(idx)
                return
    elif mode==3:
        for idx in Places.ids(mode,far_view,group):
            var d=Places.DATA[idx]
            if pt.distance_to(Vector2(d[1],d[2]))<maxf(span*.022,.155):
                visit(idx)
                return
func _input(e):
    if not hud:return
    if e is InputEventKey and e.pressed and not e.echo:
        if info:
            if e.keycode==KEY_ESCAPE:act("close")
            return
        if city.orbital:
            match e.keycode:
                KEY_TAB,KEY_M:act("tourback" if city.tour_id>=0 else "map")
                KEY_7:act("weekend")
                KEY_ESCAPE,KEY_H:act("minimal")
                KEY_SPACE:act("clock")
                KEY_LEFT,KEY_Q:act("tourprev" if city.tour_id>=0 else "shot"+str(city.shot-1))
                KEY_RIGHT,KEY_E:act("tournext" if city.tour_id>=0 else "shot"+str(city.shot+1))
                KEY_UP,KEY_EQUAL,KEY_PLUS:act("plus")
                KEY_DOWN,KEY_MINUS:act("minus")
                KEY_1,KEY_2,KEY_3,KEY_4,KEY_5:act("shot"+str(e.keycode-KEY_1))
                KEY_R:act("shot0")
            return
        match e.keycode:
            KEY_M:act("shot0")
            KEY_ESCAPE,KEY_HOME,KEY_R:act("reset")
            KEY_TAB:act("wide" if not far_view else "core")
            KEY_SPACE:act("top")
            KEY_L:act("pins")
            KEY_LEFT,KEY_Q:spin_goal-=.27
            KEY_RIGHT,KEY_E:spin_goal+=.27
            KEY_UP,KEY_EQUAL,KEY_PLUS:act("plus")
            KEY_DOWN,KEY_MINUS:act("minus")
            KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7:act("mode"+str(e.keycode-KEY_1))
    if e is InputEventScreenTouch:
        prev_touch=Time.get_ticks_msec()
        if e.pressed:
            touch[e.index]=e.position
            if touch.size()==1:begin(e.position,false)
            else:pinching=true;drag=false;scrubbing=false;pressed=""
        else:
            touch.erase(e.index)
            if touch.is_empty():
                if not pinching:end(e.position)
                pinching=false
        return
    if e is InputEventScreenDrag:
        if not touch.has(e.index):return
        if touch.size()==2 and not info:
            var p=touch.values()
            var before=p[0]-p[1]
            touch[e.index]=e.position
            var q=touch.values()
            var after=q[0]-q[1]
            if after.length()>12 and before.length()>12:
                zoom_at(before.length()/after.length(),(q[0]+q[1])*.5)
                if city.orbital:
                    city.az+=before.angle_to(after)
                    city.place()
                else:spin_goal+=before.angle_to(after)
        elif not pinching:
            touch[e.index]=e.position
            move_pointer(e.position)
        return
    if prev_touch>0 and Time.get_ticks_msec()-prev_touch<700:return
    if e is InputEventMouseButton:
        if e.button_index in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT,MOUSE_BUTTON_MIDDLE]:
            if e.pressed:begin(e.position,e.button_index!=MOUSE_BUTTON_LEFT or e.shift_pressed)
            else:end(e.position)
        elif e.pressed and not info and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            zoom_at(.84 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 1./.84,e.position)
    elif e is InputEventMouseMotion:
        move_pointer(e.position)
        var key=hud.hit(e.position/unit)
        if hud.hover!=key:
            hud.hover=key
            Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if key not in ["","blank"] else Input.CURSOR_ARROW)
            hud.queue_redraw()
    elif e is InputEventMagnifyGesture and not info:
        zoom_at(1./e.factor,e.position)

