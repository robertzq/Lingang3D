extends Node3D
## Shared, accelerated exhibition clock. Traffic keeps moving when the sun is held.
const Traffic=preload("res://traffic.gd")
const Metro=preload("res://metro.gd")
const Vessels=preload("res://vessels.gd")
const TITLES=["滴水湖","环湖大道","轨交 16 号线","东海大桥","海上航线"]
# focus x, z, range, orbit yaw, depression and focal height
const SHOTS=[
    [0.,0.,2.72,78.,11.25,.008],
    [1.32,.49,.96,26.,35.,.02],
    [-1.53,-1.55,.86,-25.,36.,.035],
    [-1.38,6.56,1.87,6.,13.,.0],
    [2.18,4.05,1.27,52.,14.,.012]
]
var time=17.63
var flowing=true
var speed=1.
var seconds=0.
var night=0.
var phase=Vector4.ZERO
var orbital=true
var shot=0
var tour_id=-1
var tour_focus=Vector3.ZERO
var az=0.
var tilt=0.
var radius=0.
var zoom=1.
var train_id=0
var camera:Camera3D
var sun:DirectionalLight3D
var dome:MeshInstance3D
var street:MultiMeshInstance3D
var glow:ShaderMaterial
var weather=[]
var host
var traffic
var metro
var boats
var update_at=-20.
var dirty=true
var night_on=true

func setup(parent,sea):
    host=parent
    camera=host.camera
    sun=host.sun
    dome=MeshInstance3D.new()
    dome.mesh=SphereMesh.new()
    dome.mesh.radius=112.
    dome.mesh.height=224.
    dome.mesh.radial_segments=44
    dome.mesh.rings=22
    dome.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var mat=ShaderMaterial.new()
    mat.shader=preload("res://sky.gdshader")
    dome.material_override=mat
    add_child(dome)
    weather=[mat,sea]
    for layer in host.items:
        weather.append(layer[4])
        if layer[1].begins_with("Icon"):layer[4].set_shader_parameter("landmark",true)
    street=MultiMeshInstance3D.new()
    var batch=MultiMesh.new()
    batch.transform_format=MultiMesh.TRANSFORM_3D
    batch.use_custom_data=true
    var q=QuadMesh.new()
    q.size=Vector2.ONE
    batch.mesh=q
    var lights=FileAccess.get_file_as_bytes("res://art/lamps.dat").to_float32_array()
    batch.instance_count=lights.size()/4
    for i in range(batch.instance_count):
        var j=i*4
        var p=Vector3(lights[j],lights[j+2],lights[j+1])
        batch.set_instance_transform(i,Transform3D(Basis.IDENTITY,p))
        batch.set_instance_custom_data(i,Color(lights[j+3],fposmod(i*.61803,1.),0,1))
    glow=ShaderMaterial.new()
    glow.shader=preload("res://lamps.gdshader")
    street.material_override=glow
    street.multimesh=batch
    street.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(street)
    traffic=Traffic.new()
    metro=Metro.new()
    boats=Vessels.new()
    for group in [traffic,metro,boats]:
        add_child(group)
        group.setup()
    frame(0)
    tick(0.)

func tour(idx):
    var d=host.Places.DATA[idx]
    var view=host.Places.VIEWS[idx]
    tour_id=idx
    shot=-1
    zoom=1.
    orbital=true
    az=deg_to_rad(view[0])
    tilt=deg_to_rad(view[1]-6.)
    radius=(.57 if idx==33 else d[3])*(.98 if idx in [80,81] else .85)
    tour_focus=Vector3(d[1]+view[3],view[2],-d[2]-view[4])
    dirty=true
    place()
    host.refresh()

func frame(index):
    tour_id=-1
    shot=posmod(index,SHOTS.size())
    az=deg_to_rad(SHOTS[shot][3])
    tilt=deg_to_rad(SHOTS[shot][4])
    radius=SHOTS[shot][2]
    zoom=1.
    orbital=true
    if shot==2:
        var best=999.
        for i in range(metro.TRAINS):
            var pos=metro.heads.get_instance_transform(i).origin
            var d=pos.distance_to(Vector3(-1.4,0.,-1.4))
            if d<best:
                best=d
                train_id=i
    dirty=true
    place()
    host.refresh()

func place():
    dome.visible=orbital
    if not orbital:return
    camera.projection=Camera3D.PROJECTION_PERSPECTIVE
    camera.near=.015
    camera.far=145.
    sun.directional_shadow_max_distance=9.
    var cfg=SHOTS[shot]
    var focus=Vector3(cfg[0],cfg[5],cfg[1])
    if tour_id>=0:
        focus=tour_focus
    elif shot==4:
        focus=boats._hulls[1].get_instance_transform(0).origin+Vector3(0,.04,0)
    elif shot==2:
        focus=metro.heads.get_instance_transform(train_id).origin.lerp(metro.tails.get_instance_transform(train_id).origin,.5)
    var dist=radius*zoom
    var ratio=clampf(1.35/max(.55,host.screen.aspect()),1.,2.6)
    var offset=Vector3(sin(az)*cos(tilt),sin(tilt),cos(az)*cos(tilt))*dist
    camera.fov=clampf(43.+(ratio-1.)*22.,39.,81.)
    if shot==0:
        offset*=1.+(ratio-1.)*.26
    if tour_id>=0:
        var aspect=host.screen.aspect()
        var lens=tan(deg_to_rad(camera.fov*.5))
        offset*=maxf(1.,.57/(maxf(.28,aspect)*lens))
        # Leave room below the subject for the time controls.
        focus.y-=offset.length()*lens*(.24 if aspect>1.7 else .15)
        camera.near=.004
    camera.position=focus+offset
    camera.look_at(focus,Vector3.UP)
    dome.position=camera.position
    sun.shadow_opacity=.71

func daylight(h):
    time=fposmod(h,24.)
    dirty=true
    if host.hud:host.hud.queue_redraw()
func tick(dt):
    var delta=clampf(dt,0.,.18)
    seconds+=delta
    var old_min=int(time*60.)
    if flowing:
        var near_sunset=minf(absf(time-18.15),absf(time-5.85))
        var rate=lerpf(.0175,.182,smoothstep(.52,1.79,near_sunset))
        time=fposmod(time+delta*rate*speed,24.)
    if host.hud and old_min!=int(time*60.):host.hud.queue_redraw()
    if dirty or seconds-update_at>.047:
        update_at=seconds
        environment()
    var size=host.span if not orbital else radius*zoom
    glow.set_shader_parameter("span",size)
    street.visible=night>.01 and size<32.
    if traffic:
        traffic.route_overlay=not orbital and host.mode==1
        traffic.tick(seconds,night,size)
        boats.tick(seconds,night,size)
        metro.tick(seconds,night,size)
        if orbital and shot in [2,4]:place()

func environment():
    var ang=(time-6.)*PI/12.
    var height=sin(ang)
    var sun_pos=Vector3(cos(ang),height,-.33+.58*max(0.,height)).normalized()
    var daylight_k=smoothstep(-.236,.17,height)
    var amber=smoothstep(-.28,.047,height)*(1.-smoothstep(.11,.405,height))
    var dusk=1.-smoothstep(-.17,.337,height)
    night=dusk if night_on else 0.
    phase=Vector4(daylight_k,amber,night,time)
    var env=camera.environment
    var shade=Color("5d85c5").lerp(Color("d8e9ff"),daylight_k)
    env.ambient_light_color=shade.lerp(Color("adb5d8"),amber*.86)
    env.ambient_light_energy=lerpf(.151,.416,daylight_k)-.062*amber
    sun.light_color=Color("fffaee").lerp(Color("ffaf6b"),amber)
    sun.light_energy=(.277+amber*.093)*smoothstep(-.107,.11,height)
    sun.look_at(-Vector3(sun_pos.x,max(.17,sun_pos.y),sun_pos.z),Vector3.UP)
    if not orbital and height>.5:
        # The oblique sun makes road and roof edges readable in plan view.
        sun.rotation_degrees=Vector3(-44.,-47.,0.)
        sun.light_energy=.268
    # A lower atmospheric haze gives this planning model a distant city edge.
    for m in weather:
        if dirty:m.set_shader_parameter("cinematic",orbital)
        m.set_shader_parameter("solar",sun_pos)
        m.set_shader_parameter("phase",phase)
    for m in [weather[0],weather[1]]:
        m.set_shader_parameter("seconds",seconds)
    for it in host.items:
        if it[2]==3:it[4].set_shader_parameter("seconds",seconds)
    glow.set_shader_parameter("lights",night)
    glow.set_shader_parameter("cinema",orbital)
    dirty=false

