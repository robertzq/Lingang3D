extends Node3D
## Animated water traffic. All local hulls point along +X, with +Z to starboard.
## Paths are in the map's (east, south) plane. Only the owning scene drives time.

const LAKE := -.009
const SEA := -.03
const SAILS := 7
const SHIPS := 3
const COUNT := SAILS + SHIPS
const START := [0., .205, .903, 1.656, 2.345, 3.234, 3.455, 0., 6.84, 0.]
const OFFSET := [0., -.065, .018, -.048, .043, -.016, .09, 0., 0., 0.]
const SCALE := [1.1, .86, .92, 1., .89, 1.04, .80, 1., .78, .9]
const PAINT := ["f67c3d","ffbe4f","288db4","f17057","f8c755","f58b48","44b4c6"]

# All draw calls are instanced. Surface colours store an extra channel for the
# paint class: body, sail trim, window band or navigation lamp.
const SOLID := """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform float night;
varying vec3 paint;
void vertex() {
    vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL);
    float light = .72 + .24*abs(dot(n,normalize(vec3(-.64,.83,.37)))) + .04*n.y;
    vec3 c = COLOR.rgb;
    if (COLOR.a > .2 && COLOR.a < .45) c = INSTANCE_CUSTOM.rgb;
    vec3 rgb = c*light*mix(vec3(1.),vec3(.63,.79,.94),night);
    if (COLOR.a > .5) {
        vec3 lamp = COLOR.a > .9 ? c : vec3(1.,.78,.41);
        rgb = mix(c, lamp, night);
    }
    paint = OUTPUT_IS_SRGB ? rgb : pow(rgb,vec3(2.2));
}
void fragment() { ALBEDO = paint; }
"""

# The strip bends into the previous course. A translucent keel trail, two
# feathered crests and a faint reflected stern light share the same geometry.
const FOAM := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;
uniform float night;
uniform float seconds;
varying float phase;
void vertex() {
    phase = INSTANCE_CUSTOM.g;
    VERTEX.z += UV.x * UV.x * (INSTANCE_CUSTOM.r-.5) * 2.35;
}
void fragment() {
    float t = UV.x;
    float v = UV.y*2.-1.;
    float p = t*57. - seconds*2.2 + 10.*phase;
    float width = .038 + t*.82;
    float d = abs(abs(v) - width - .015*sin(p*.63+v*6.));
    float aa = min(.12, fwidth(d)*.55);
    float edge = 1.-smoothstep(.011, .063 + aa + .085*t, d);
    float centre = (1.-smoothstep(0.,.115+t*.33,abs(v)))*smoothstep(.16,.32,t);
    float fade = smoothstep(.0,.07,t)*(1.-smoothstep(.25,1.,t));
    float ripple = .82+.12*sin(p)+.06*cos(p*1.87+v*13.);
    float warm = night*centre*(1.-smoothstep(.31,.64,t));
    vec3 c = mix(mix(vec3(.97,1.,1.),vec3(.46,.84,.93),night),vec3(1.,.71,.38),warm);
    ALBEDO = OUTPUT_IS_SRGB ? c : pow(c,vec3(2.2));
    ALPHA = fade*ripple*min(.85,.79*edge+.43*centre+warm*.4);
}
"""

# Two tiny camera-facing glows per vessel instead of per-vessel dynamic lights.
const BEACON := """
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, fog_disabled;
uniform float night;
varying vec3 tint;
void vertex() {
    tint = INSTANCE_CUSTOM.rgb;
    float size = length(MODEL_MATRIX[0].xyz);
    MODELVIEW_MATRIX = mat4(vec4(size,0.,0.,0.),vec4(0.,size,0.,0.),
                            vec4(0.,0.,size,0.),MODELVIEW_MATRIX[3]);
}
void fragment() {
    float r = length(UV-.5)*2.;
    float glare = .87*(1.-smoothstep(.04,.28,r))+.42*pow(max(0.,1.-r),2.);
    ALBEDO = OUTPUT_IS_SRGB ? tint : pow(tint,vec3(2.2));
    ALPHA = night*glare;
}
"""

var _hulls: Array[MultiMesh] = []
var _wakes: MultiMesh
var _glows: MultiMesh
var _lights: MultiMeshInstance3D
var _routes: Array[Curve3D] = []
var _materials: Array[ShaderMaterial] = []
var _phase := -1.

# Local mesh coordinates are fractions of hull length. A single surface carries
# every hull, rig, stripe and cabin detail of each prototype.
class Boat:
    var xyz := PackedVector3Array()
    var normals := PackedVector3Array()
    var paint := PackedColorArray()

    func face(a: Vector3, b: Vector3, c: Vector3, color: Color) -> void:
        var n := (b-a).cross(c-a).normalized()
        xyz.append(a)
        xyz.append(c)
        xyz.append(b)
        for k in 3:
            normals.append(n)
            paint.append(color)

    func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, color: Color) -> void:
        face(a,b,c,color)
        face(a,c,d,color)

    func prism(points: PackedVector2Array, low: float, high: float, color: Color,
            top: Color, bevel := 1.) -> void:
        var n := points.size()
        var upper := PackedVector3Array()
        var lower := PackedVector3Array()
        for p in points:
            upper.append(Vector3(p.x,high,p.y))
            lower.append(Vector3(p.x*bevel,low,p.y*bevel))
        for j in n:
            var k := (j+1)%n
            quad(lower[j],upper[j],upper[k],lower[k],color)
        for j in range(1,n-1):
            face(upper[0],upper[j+1],upper[j],top)
            face(lower[0],lower[j],lower[j+1],color)

    func box(x: float, y: float, z: float, w: float, h: float, d: float,
            color: Color, kind := 0.) -> void:
        var tint := Color(color,kind)
        prism(PackedVector2Array([Vector2(x-w/2.,z-d/2.),Vector2(x+w/2.,z-d/2.),
                Vector2(x+w/2.,z+d/2.),Vector2(x-w/2.,z+d/2.)]), y, y+h, tint,tint)

    func sail(foot: float, head: float, reach: float, rake: float, side: float) -> void:
        # Cambered panels taper to a common mast. Leave a contrasting stripe
        # below the head and across the foot for legibility in the aerial view.
        var heights := [0., .13, .61, .75, .98]
        for i in range(heights.size()-1):
            var corners: Array[Vector3] = []
            for j in [i,i+1]:
                var t: float = heights[j]
                var start := Vector3(foot+rake*t, .17+t*head,0)
                var end := start + Vector3(reach,.066,side)*(1.-t)
                corners.append(start)
                corners.append(start.lerp(end,.47)+Vector3(0,0,.095*(1.-t)))
                corners.append(end)
            var c := Color("fff9eb",.32 if i == 0 or i == 2 else 0.)
            for j in 2:
                quad(corners[j],corners[j+1],corners[j+4],corners[j+3],c)

    func yacht() -> void:
        var deck := PackedVector2Array([Vector2(-.45,-.11),Vector2(-.13,-.145),
            Vector2(.24,-.095),Vector2(.55,0),Vector2(.24,.095),
            Vector2(-.13,.145),Vector2(-.45,.11)])
        prism(deck,-.058,.087,Color("284963",0.),Color("fff3d9",0.),.78)
        box(-.16,.085,0,.23,.05,.16,Color("5993a4"))
        box(.043,.08,0,.022,1.004,.022,Color("f9e9c8"))
        sail(.035,.90,-.53,.005,.21)
        sail(.49,.77,-.40,-.41,-.045)
        box(.04,1.074,0,.044,.039,.044,Color("ffe9af"),1.)
        box(-.43,.08,0,.047,.035,.15,Color("f6c179"),1.)

    func freighter() -> void:
        var deck := PackedVector2Array([Vector2(-.48,-.079),Vector2(.34,-.09),
                Vector2(.46,-.055),Vector2(.52,0),Vector2(.46,.055),
                Vector2(.34,.09),Vector2(-.48,.079),Vector2(-.5,0)])
        prism(deck,-.02,.023,Color("c9583e",0.),Color("ac5843",0.),.90)
        prism(deck,.021,.07,Color("223f54",0.),Color("f2e3c7",0.),.97)
        # Eight bays of stacked cargo and a stepped aft wheelhouse.
        var palette := ["e0714b","478697","dfac58","39627e","7eb9ae","f4e6bf"]
        for j in 8:
            for k in 3:
                var color := Color(palette[(j*7+k*2+j*k)%palette.size()])
                box(-.235+.079*j,.069,.051*(k-1),.074,.041+.012*((j+k)%3),.047,color)
        box(-.368,.066,0,.104,.094,.112,Color("f5e9ce"))
        box(-.368,.153,0,.114,.025,.148,Color("32607a"),.66)
        box(-.368,.177,0,.125,.012,.16,Color("fff9e9"))
        box(-.45,.069,0,.036,.09,.05,Color("bc4e3a"))
        box(-.45,.153,0,.039,.021,.054,Color("2a455b"))
        box(.421,.069,0,.012,.071,.012,Color("faf3df"))
        box(.421,.139,0,.021,.014,.021,Color("fff7d1"),1.)

    func mesh() -> ArrayMesh:
        var arrays := []
        arrays.resize(Mesh.ARRAY_MAX)
        arrays[Mesh.ARRAY_VERTEX] = xyz
        arrays[Mesh.ARRAY_NORMAL] = normals
        arrays[Mesh.ARRAY_COLOR] = paint
        var result := ArrayMesh.new()
        result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
        return result

func _wake_strip() -> ArrayMesh:
    var points := PackedVector3Array()
    var uv := PackedVector2Array()
    var idx := PackedInt32Array()
    for i in 11:
        var t := i*.1
        for k in 2:
            points.append(Vector3(.29-2.84*t,0.,(k-.5)*1.18))
            uv.append(Vector2(t,k))
        if i < 10:
            var a := i*2
            idx.append_array(PackedInt32Array([a,a+1,a+2,a+1,a+3,a+2]))
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = points
    arrays[Mesh.ARRAY_TEX_UV] = uv
    arrays[Mesh.ARRAY_INDEX] = idx
    var result := ArrayMesh.new()
    result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    return result

func _material(code: String) -> ShaderMaterial:
    var mat := ShaderMaterial.new()
    mat.shader = Shader.new()
    mat.shader.code = code
    _materials.append(mat)
    return mat

func _batch(label: String, mesh: Mesh, count: int, mat: ShaderMaterial) -> MultiMesh:
    var node := MultiMeshInstance3D.new()
    var mm := MultiMesh.new()
    mm.transform_format = MultiMesh.TRANSFORM_3D
    mm.use_custom_data = true
    mm.use_colors = true
    mm.mesh = mesh
    mm.instance_count = count
    for i in count:
        mm.set_instance_color(i,Color.WHITE)
    node.name = label
    node.multimesh = mm
    node.material_override = mat
    node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(node)
    return mm

func _loop(points: Array, level: float) -> Curve3D:
    var route := Curve3D.new()
    route.bake_interval = .006 if level == LAKE else .024
    var n := points.size()
    for i in range(n+1):
        var p: Vector2 = points[i%n]
        var prev: Vector2 = points[(i+n-1)%n]
        var next: Vector2 = points[(i+1)%n]
        var dir := (next-prev).normalized()
        var tangent := Vector3(dir.x,0.,dir.y)*.32
        route.add_point(Vector3(p.x,level,p.y), -tangent*p.distance_to(prev),
                tangent*p.distance_to(next))
    return route

func setup() -> void:
    if not _routes.is_empty():
        return
    # The first circuit stays between the three islands and the central buoy.
    # The outer circuits stay on opposite sides of the Donghai Bridge.
    _routes.append(_loop([Vector2(.63,.55),Vector2(.25,.66),Vector2(-.15,.36),
        Vector2(-.58,.285),Vector2(-.71,-.02),Vector2(-.56,-.50),Vector2(-.24,-.69),
        Vector2(.08,-.29),Vector2(.60,-.22),Vector2(.86,.10)],LAKE))
    _routes.append(_loop([Vector2(2.18,4.05),Vector2(4.46,2.08),Vector2(4.39,-.84),
        Vector2(5.68,-1.45),Vector2(7.12,-1.03),Vector2(7.4,1.7),
        Vector2(6.29,4.42),Vector2(2.60,6.2),Vector2(1.35,5.19)],SEA))
    _routes.append(_loop([Vector2(-5.4,6.9),Vector2(-3.51,6.76),Vector2(-3.9,8.8),
        Vector2(-11.54,9.1),Vector2(-15.1,8.37),Vector2(-14.3,6.9),
        Vector2(-11.8,7.57),Vector2(-10.,7.9),Vector2(-8.,7.82)],SEA))
    var paint := _material(SOLID)
    var yacht := Boat.new()
    yacht.yacht()
    var ship := Boat.new()
    ship.freighter()
    _hulls.append(_batch("Dinghies",yacht.mesh(),SAILS,paint))
    _hulls.append(_batch("Freighters",ship.mesh(),SHIPS,paint))
    _wakes = _batch("Wake",_wake_strip(),COUNT,_material(FOAM))
    _glows = _batch("Lanterns",QuadMesh.new(),COUNT*2,_material(BEACON))
    _lights = get_node("Lanterns")
    for i in COUNT:
        if i < SAILS:
            _hulls[0].set_instance_custom_data(i,Color(PAINT[i]))
        _glows.set_instance_custom_data(2*i,Color("ffe3a7"))
        _glows.set_instance_custom_data(2*i+1,Color("ffc279"))
    tick(0.,0.,7.9)

func tick(sim_seconds: float, night: float, span: float) -> void:
    if _routes.is_empty():
        return
    if _phase != night:
        _phase = night
        for mat in _materials:
            mat.set_shader_parameter("night",night)
        _lights.visible = night > .01
    _materials[1].set_shader_parameter("seconds",sim_seconds)
    var scale_lake := lerpf(.038,.086,smoothstep(.3,7.9,span))
    var scale_sea := lerpf(.245,.344,smoothstep(1.,12.,span))
    for i in COUNT:
        var yacht := i < SAILS
        var path := _routes[0 if yacht else (2 if i == COUNT-1 else 1)]
        var length := path.get_baked_length()
        var speed := .014 if yacht else (.028 if i != COUNT-1 else .024)
        var d := fposmod(START[i]+sim_seconds*speed,length)
        var size: float = SCALE[i]*(scale_lake if yacht else scale_sea)
        var p := path.sample_baked(d)
        var tail := path.sample_baked(fposmod(d-.016,length))
        var nose := path.sample_baked(fposmod(d+.016,length))
        var forward := (nose-tail).normalized()
        var right := forward.cross(Vector3.UP)
        var basis := Basis(forward,Vector3.UP,right).scaled(Vector3.ONE*size)
        p += right*OFFSET[i]
        var roll := .084+.036*sin(1.68*sim_seconds+i*2.) if yacht else .008*sin(sim_seconds+i)
        var hull := Transform3D(basis*Basis(Vector3.RIGHT,roll),p)
        _hulls[0 if yacht else 1].set_instance_transform(i if yacht else i-SAILS,hull)
        var aft := path.sample_baked(fposmod(d-size*2.55,length))
        var bend := clampf((aft-p).dot(right)/size+OFFSET[i]/size,-1.12,1.12)
        _wakes.set_instance_custom_data(i,Color(.5+bend/2.35,i*.09,0.,1.))
        _wakes.set_instance_transform(i,Transform3D(basis,p+Vector3.UP*.0009))
        if _lights.visible:
            var mast := Vector3(.04,1.11,0.) if yacht else Vector3(.421,.153,0.)
            var stern := Vector3(-.43,.115,0.) if yacht else Vector3(-.368,.179,0.)
            var radius := (.4+.29*smoothstep(.3,5.,span)) if yacht else .21
            var glow := Basis.IDENTITY.scaled(Vector3.ONE*size*radius)
            _glows.set_instance_transform(i*2,Transform3D(glow,hull*mast))
            _glows.set_instance_transform(i*2+1,Transform3D(glow,hull*stern))
