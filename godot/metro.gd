extends Node3D
## Line 16. Underground sections are raised to the surface for the planning model.
## Positions use the mapped centreline. Vehicle size, separation and clock are illustrative.
const Route = preload("res://art/metro_path.gd")
const TRAINS = 8
const CARS = 6
const SPEED = 0.224
const RAMP = 1.75
const UP = Vector3.UP
const DECK = Color("315664")
const EDGE = Color("82afb2")
const LINE = Color("11ae9b")
const IVORY = Color("fff4d9")
const LAMP = Color(1.0, .92, .61, .18)
const TAIL = Color(1.0, .17, .10, .18)
const WINDOW = Color(.045, .15, .20, .4)
const CAB = Color(.06, .16, .22, .78)
const BODY = Color(.99, 1., .96, .78)
const STRIPE = Color(.01, .78, .67, .78)

var path := Curve3D.new()
var total := 0.0
var half_period := 0.0
var stops := PackedFloat32Array()
var material := ShaderMaterial.new()
var builder := SurfaceTool.new()
var heads: MultiMesh
var coaches: MultiMesh
var tails: MultiMesh
var beams: MultiMesh
var beam_light := ShaderMaterial.new()

func setup() -> void:
    if heads != null: return
    name = "Metro16"
    path.bake_interval = .016
    for point in Route.POINTS:
        path.add_point(Vector3(point.x, 0., -point.y))
    total = path.get_baked_length()
    # Centre the enlarged six-car consist between the two end buffers.
    stops = PackedFloat32Array([Route.STOPS[0] + .14, Route.STOPS[1], Route.STOPS[2], total - .21])
    half_period = (stops[3] - stops[0]) / SPEED + 3. * RAMP + 1.5 + 2.1 * 2. + .75
    material.shader = Shader.new()
    # Vertex alpha tags static concrete, carriage paint, windows and lamps.
    material.shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float night = 0.0;
void fragment() {
    vec3 c = COLOR.rgb;
    if (COLOR.a > .90) {
        c *= mix(vec3(1.), vec3(.31,.48,.62), night);
    } else if (COLOR.a > .65) {
        c *= mix(vec3(1.), vec3(.60,.75,.87), night);
    } else if (COLOR.a > .30) {
        c = mix(c, vec3(1.,.83,.39), night);
    } else {
        c *= .96 + night * .35;
    }
    ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
"""
    var track := MeshInstance3D.new()
    track.name = "PlatformsAndRails"
    builder.begin(Mesh.PRIMITIVE_TRIANGLES)
    _build_track()
    for i in 3:
        _platform(stops[i])
    track.mesh = builder.commit()
    track.material_override = material
    track.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(track)
    heads = _fleet("Cabs", 1, TRAINS)
    tails = _fleet("RearCabs", -1, TRAINS)
    coaches = _fleet("Coaches", 0, TRAINS * (CARS - 2))
    _setup_beams()
    tick(0., 0., 7.9)

func _setup_beams() -> void:
    # One instanced pool of light per cab, instead of eight real-time spotlights.
    beam_light.shader = Shader.new()
    beam_light.shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;
uniform float night;
void fragment(){
    float d = abs(UV.y - .5);
    float penumbra = 1. - smoothstep(.05, .16 + .33 * UV.x, d);
    ALBEDO = vec3(1.,.84,.50);
    ALPHA = night * penumbra * (1.-UV.x) * (1.-UV.x);
}
"""
    builder.begin(Mesh.PRIMITIVE_TRIANGLES)
    for uv: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.ZERO, Vector2.ONE, Vector2.DOWN]:
        builder.set_uv(uv)
        builder.add_vertex(Vector3(uv.x,0,uv.y-.5))
    beams = MultiMesh.new()
    beams.transform_format = MultiMesh.TRANSFORM_3D
    beams.mesh = builder.commit()
    beams.instance_count = TRAINS
    var group := MultiMeshInstance3D.new()
    group.name = "Headlights"
    group.multimesh = beams
    group.material_override = beam_light
    group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(group)

func _fleet(label: String, kind: int, count: int) -> MultiMesh:
    builder.begin(Mesh.PRIMITIVE_TRIANGLES)
    _build_car(kind)
    var mesh := MultiMesh.new()
    mesh.transform_format = MultiMesh.TRANSFORM_3D
    mesh.mesh = builder.commit()
    mesh.instance_count = count
    var group := MultiMeshInstance3D.new()
    group.name = label
    group.multimesh = mesh
    group.material_override = material
    group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(group)
    return mesh

func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, color: Color) -> void:
    builder.set_color(color)
    for p in [a,b,c,a,c,d]:
        builder.add_vertex(p)

func _box(frame: Transform3D, pos: Vector3, size: Vector3, color: Color) -> void:
    var a := frame * (pos - size * .5)
    var x := frame.basis.x * size.x
    var y := frame.basis.y * size.y
    var z := frame.basis.z * size.z
    var side := Color(color.r*.75, color.g*.82, color.b*.90, color.a)
    _quad(a+y, a+y+x, a+y+x+z, a+y+z, color)
    _quad(a, a+x, a+x+y, a+y, side)
    _quad(a+z, a+z+x, a+z+x+y, a+z+y, side)
    _quad(a, a+y, a+y+z, a+z, side)
    _quad(a+x, a+x+y, a+x+y+z, a+x+z, side)

func _base(s: float) -> Vector3:
    var pos := path.sample_baked(s)
    pos.y = .033 + .025 * smoothstep(Route.PORTAL - .15, Route.PORTAL + .55, s)
    return pos

func _frame(s: float) -> Transform3D:
    var along := (_base(minf(total,s+.022)) - _base(maxf(0.,s-.022))).normalized()
    var side := along.cross(UP).normalized()
    return Transform3D(Basis(along, side.cross(along), side), _base(s))

func _lane(s: float) -> float:
    return .015 * smoothstep(.39, .74, minf(s, total-s))

func _rail(a: Transform3D, b: Transform3D, za: float, zb: float, width: float, h: float, c: Color) -> void:
    _quad(a * Vector3(0,h,za-width), a * Vector3(0,h,za+width),
        b * Vector3(0,h,zb+width), b * Vector3(0,h,zb-width), c)

func _build_track() -> void:
    var count := ceili(total / .048)
    var a := _frame(0.)
    var za := 0.
    for i in range(1, count + 1):
        var s := total * i / count
        var b := _frame(s)
        var zb := _lane(s)
        _rail(a,b,0.,0.,.032,0.,DECK)
        for side: float in [-1., 1.]:
            var lip := .032 * side
            _quad(a * Vector3(0,0,lip), b * Vector3(0,0,lip),
                b * Vector3(0,-.009,lip), a * Vector3(0,-.009,lip), EDGE)
            _rail(a,b,.030*side,.030*side,.002,.0006,LINE)
            if side < 0. and za == 0. and zb == 0.: continue
            for off: float in [-.0055,.0055]:
                _rail(a,b,za*side+off,zb*side+off,.0012,.001,EDGE)
        if i % 3 == 0:
            _box(b, Vector3(0,-b.origin.y*.5-.01,0), Vector3(.014,b.origin.y,.024), EDGE)
            _box(b, Vector3(0,-.011,0), Vector3(.022,.009,.055), DECK)
        a = b
        za = zb

func _platform(s: float) -> void:
    var frame := _frame(s)
    var z := .031 if s < .4 else .044
    for sign_z: float in [-1.,1.]:
        var side := z * sign_z
        _box(frame, Vector3(0,.001,side), Vector3(.406,.011,.025), IVORY)
        _box(frame, Vector3(0,.007,side-.010*sign_z), Vector3(.397,.0015,.002), Color("efab32"))
        for j in range(-3,4):
            _box(frame, Vector3(j*.053,.022,side), Vector3(.003,.034,.003), DECK)
        _box(frame, Vector3(0,.039,side), Vector3(.342,.005,.021), LINE)
        for j in range(-2,3):
            _box(frame, Vector3(j*.061,.042,side), Vector3(.056,.003,.015), IVORY)
            _box(frame, Vector3(j*.061,.035,side-.009*sign_z), Vector3(.044,.0025,.002), LAMP)
        for end: float in [-1.,1.]:
            _box(frame, Vector3(.19*end,.021,side), Vector3(.003,.030,.003), DECK)
            _box(frame, Vector3(.19*end,.037,side), Vector3(.007,.004,.007), LAMP)

func _build_car(kind: int) -> void:
    var f := Transform3D.IDENTITY
    var cab := kind != 0
    var front := .305 if cab else .47
    var length := front + .47
    var mid := (front - .47)*.5
    _box(f, Vector3(0,.12,0), Vector3(.83,.20,.70), CAB)
    _box(f, Vector3(mid,.54,0), Vector3(length,.75,.88), BODY)
    _box(f, Vector3(mid,.31,0), Vector3(length,.16,.91), STRIPE)
    _box(f, Vector3(mid,.94,0), Vector3(length,.08,.79), BODY)
    _box(f, Vector3(mid,1.,0), Vector3(.35,.065,.43), Color(.62,.77,.78,.78))
    for side: float in [-1.,1.]:
        var z := .448*side
        for j in 4:
            var left := -.44 + (length-.02) * j / 4.
            var right := left + (length-.14)/4.
            _quad(Vector3(left,.48,z), Vector3(right,.48,z),
                Vector3(right,.82,z), Vector3(left,.82,z), WINDOW)
        _box(f, Vector3(mid,.92,.416*side), Vector3(length,.075,.075), STRIPE)
    if !cab:
        _box(f, Vector3(.49,.49,0), Vector3(.067,.63,.70), CAB)
        return
    # The outward end of each cab has a sloping windscreen, a nose and two lamps.
    _box(f, Vector3(.381,.31,0), Vector3(.174,.35,.83), BODY)
    _quad(Vector3(.47,.47,-.41), Vector3(.47,.47,.41),
        Vector3(.304,.978,.393), Vector3(.304,.978,-.393), CAB)
    for side: float in [-1.,1.]:
        _quad(Vector3(.302,.47,.41*side), Vector3(.47,.47,.41*side),
            Vector3(.304,.978,.393*side), Vector3(.302,.978,.393*side), CAB)
        _box(f, Vector3(.473,.36,.27*side), Vector3(.034,.17,.22), LAMP if kind > 0 else TAIL)
    _box(f, Vector3(.349,.872,0), Vector3(.025,.078,.42), LAMP if kind > 0 else TAIL)

func _distance(t: float) -> float:
    # Integrate constant acceleration, cruising and braking. Mirror the timetable
    # on the return journey so every car stops fully before the consist reverses.
    t -= 1.5
    for j in 3:
        var distance := stops[j+1] - stops[j]
        var duration := distance / SPEED + RAMP
        if t <= 0.: return stops[j]
        if t < RAMP: return stops[j] + SPEED * t*t / (2.*RAMP)
        if t < duration-RAMP: return stops[j] + SPEED * (t-RAMP*.5)
        if t < duration: return stops[j+1] - SPEED * (duration-t)*(duration-t) / (2.*RAMP)
        t -= duration + 2.1
    return stops[3]

func tick(sim_seconds: float, night: float, span: float) -> void:
    material.set_shader_parameter("night", clampf(night,0.,1.))
    beam_light.set_shader_parameter("night", night)
    beams.visible_instance_count = TRAINS if night > .015 else 0
    var zoom := smoothstep(.65, 7.9, span)
    var scale_car := Vector3(lerpf(.047,.067,zoom), lerpf(.018,.041,zoom), lerpf(.019,.032,zoom))
    var cycle := 2. * half_period
    for train in TRAINS:
        var phase := fposmod(sim_seconds + 4.2 + cycle * train / TRAINS, cycle)
        var direction := 1. if phase < half_period else -1.
        var centre := _distance(minf(phase,cycle-phase))
        for car in CARS:
            var s := centre + direction * (2.5-car) * scale_car.x
            var frame := _frame(s)
            frame.origin = frame * Vector3(0,.0016,_lane(s)*direction)
            var facing := direction if car != CARS-1 else -direction
            if car == 0 and night > .015:
                var beam := frame
                beam.origin = frame * Vector3(scale_car.x*.47*direction,.005,0)
                var reach := minf(.115, maxf(.005, (s if direction < 0. else total-s)-scale_car.x*.47))
                beam.basis = frame.basis * Basis.from_scale(Vector3(reach*direction,1.,.061*direction))
                beams.set_instance_transform(train,beam)
            frame.basis = frame.basis * Basis.from_scale(scale_car * Vector3(facing,1.,facing))
            if car == 0:
                heads.set_instance_transform(train,frame)
            elif car == CARS-1:
                tails.set_instance_transform(train,frame)
            else:
                coaches.set_instance_transform(train*(CARS-2) + car-1,frame)
