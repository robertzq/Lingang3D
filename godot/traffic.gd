extends Node3D
## Directed traffic on the atlas' OSM centre-lines. Distances in kilometres.
## Static MultiMesh instances carry route, offset and speed. All movement and
## light falloff are computed by two shared shaders, including on WebGL 2.

const Routes = preload("res://art/traffic_paths.gd")
const WIDTH := 1024
const CAR_PAINT := ["163d59","1d7481","be5537","236799","33404a","cf7733","576483","eff9ff","426360","984734"]
const LORRY_PAINT := ["b45133","be7b30","23738a","557ca3","28536c","8c413c","cfdbdc"]
var route_overlay := false
var _materials: Array[ShaderMaterial] = []

# Each texture row is one directed route sampled at constant distance.
# RG = world x/z, BA = tangent. A negative step count marks the S2 corridor.
const VERTEX_SOURCE := """
uniform sampler2D lanes : filter_nearest, repeat_disable;
uniform float seconds;
uniform float scale_km;
uniform float night;
uniform float overlay;
void vertex() {
    int row = int(INSTANCE_CUSTOM.x + 0.5);
    float count = abs(INSTANCE_CUSTOM.y);
    float progress = fract(INSTANCE_CUSTOM.z + seconds * INSTANCE_CUSTOM.w);
    float u = progress * count;
    int col = min(int(u), int(count)-1);
    vec4 a = texelFetch(lanes, ivec2(col, row), 0);
    vec4 b = texelFetch(lanes, ivec2(col+1, row), 0);
    vec4 p = mix(a, b, fract(u));
    vec2 along = normalize(p.zw);
    vec2 right = vec2(-along.y, along.x);
    float lift = INSTANCE_CUSTOM.y < 0.0 ? smoothstep(4.53, 4.66, p.y) : 0.0;
    float base = mix(mix(0.00265, 0.01235, lift), 0.01635, overlay);
    float edge = smoothstep(0.0, 0.85, min(progress, 1.0-progress) / INSTANCE_CUSTOM.w);
    float size = scale_km * edge;
    VERTEX.xz = p.xy + size * (along * VERTEX.z + right * VERTEX.x);
    VERTEX.y = base + size * VERTEX.y;
}
"""

const BODY := """
void fragment() {
    float panel = UV.x;
    vec3 paint = COLOR.rgb;
    vec3 color = paint * UV.y;
    if (panel > 0.5) color = vec3(0.085,0.175,0.235)*UV.y;
    if (panel > 1.5) color = vec3(0.93,0.92,0.86)*UV.y;
    color *= mix(vec3(1.0), vec3(0.44,0.51,0.62), night);
    if (panel > 2.5) color = mix(vec3(1.,0.97,0.79),vec3(1.,1.,0.97),night);
    if (panel > 3.5) color = mix(vec3(0.79,0.115,0.045),vec3(1.,0.145,0.055),night);
    ALBEDO = color;
}
"""

const LIGHTS := """
void fragment() {
    // Signed longitudinal distance from the bumper. UV2.x selects front/tail.
    float x = UV.x;
    float y = UV.y;
    float front = UV2.x;
    vec2 lens = vec2(abs(x)-0.265,y);
    float pair = exp(-dot(lens,lens)*12.0);
    float halo = exp(-1.8*x*x-1.15*y*y);
    float width = 0.35+0.22*max(y,0.);
    float throw_light = smoothstep(-0.2,0.28,y)*exp(-x*x/(width*width)-0.38*y*y);
    float glow = pair*0.82 + halo*0.46 + throw_light*mix(0.13,0.36,front);
    ALBEDO = mix(vec3(1.,0.055,0.009),vec3(0.86,0.964,1.),front);
    ALPHA = night * min(glow,1.);
}
"""

func setup() -> void:
    if not _materials.is_empty():
        return
    var paths := Image.create_empty(WIDTH, Routes.LANES.size(), false, Image.FORMAT_RGBAF)
    var rng := RandomNumberGenerator.new()
    rng.seed = 641902
    var cars := []
    var freight := []
    for row in Routes.LANES.size():
        var lane: Array = Routes.LANES[row]
        var steps := clampi(ceili(lane[0] / 20.0), 3, WIDTH - 1)
        _bake_lane(paths, row, steps, lane[5])
        var number: int = lane[1]
        var speed: float = float(lane[2]) * rng.randf_range(0.92,1.08) / float(lane[0])
        var offset := rng.randf()
        for j in number:
            # Offset within a slot preserves spacing when a whole lane wraps.
            var phase := fposmod(offset + (float(j) + rng.randf_range(-0.315,0.315)) / number, 1.)
            var props := Color(float(row), -float(steps) if lane[4] else float(steps), phase, speed)
            var is_truck: bool = rng.randf() < lane[3]
            var fleet: Array = freight if is_truck else cars
            var palette: Array = LORRY_PAINT if is_truck else CAR_PAINT
            fleet.append([props,Color(palette[rng.randi_range(0,palette.size()-1)])])
    var data := ImageTexture.create_from_image(paths)
    for light in [false,true]:
        var shader := Shader.new()
        var flags := "blend_add, depth_draw_never, " if light else ""
        shader.code = "shader_type spatial;\nrender_mode " + flags + "unshaded, cull_disabled, fog_disabled;\n" + VERTEX_SOURCE + (LIGHTS if light else BODY)
        var material := ShaderMaterial.new()
        material.shader = shader
        material.set_shader_parameter("lanes",data)
        _materials.append(material)
    _spawn(cars, false)
    _spawn(freight, true)
    tick(0., 0., 7.9)

func tick(sim_seconds: float, night: float, span: float) -> void:
    # Deliberately enlarge to the scale of model details when zooming out.
    var size := clampf(0.0062 + span * 0.00124, 0.0065, 0.0305)
    for mat in _materials:
        mat.set_shader_parameter("seconds", sim_seconds)
        mat.set_shader_parameter("scale_km", size)
        mat.set_shader_parameter("night", night)
        mat.set_shader_parameter("overlay", 1.0 if route_overlay else 0.0)

func _bake_lane(image: Image, row: int, steps: int, coords: Array) -> void:
    var points := PackedVector2Array()
    var distances := PackedFloat32Array()
    var length := 0.0
    for i in range(0,coords.size(),2):
        var point := Vector2(coords[i],coords[i+1]) * 0.001
        if not points.is_empty():
            var gap := point.distance_to(points[-1])
            if gap < 0.0001:
                continue
            length += gap
        points.append(point)
        distances.append(length)
    var samples := PackedVector2Array()
    var edge := 1
    for i in steps+1:
        var d := length * float(i) / steps
        while edge < points.size()-1 and distances[edge] < d:
            edge += 1
        var t := inverse_lerp(distances[edge-1],distances[edge],d)
        samples.append(points[edge-1].lerp(points[edge],t))
    for i in steps+1:
        var dir := (samples[mini(i+1,steps)]-samples[maxi(i-1,0)]).normalized()
        image.set_pixel(i,row,Color(samples[i].x,samples[i].y,dir.x,dir.y))

func _spawn(fleet: Array, truck: bool) -> void:
    var mm := MultiMesh.new()
    mm.transform_format = MultiMesh.TRANSFORM_3D
    mm.use_custom_data = true
    mm.use_colors = true
    mm.mesh = _vehicle(truck)
    mm.instance_count = fleet.size()
    mm.custom_aabb = AABB(Vector3(-24.,-0.1,-12.),Vector3(29.,0.4,23.))
    for i in fleet.size():
        mm.set_instance_transform(i,Transform3D.IDENTITY)
        mm.set_instance_custom_data(i,fleet[i][0])
        mm.set_instance_color(i,fleet[i][1])
    var node := MultiMeshInstance3D.new()
    node.name = "Freight" if truck else "Cars"
    node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    node.multimesh = mm
    add_child(node)

# Local mesh coordinates use +Z as the direction of travel. Each vehicle has
# one opaque surface and one additive surface for the four lamps and throw.
var _v := PackedVector3Array()
var _uv := PackedVector2Array()
var _uv2 := PackedVector2Array()
var _idx := PackedInt32Array()

func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, kind: float, value: float, glow := false) -> void:
    var i := _v.size()
    for p in [a,b,c,d]:
        _v.append(p)
        _uv.append(Vector2(p.x,(p.z-value)*signf(value)) if glow else Vector2(kind,value))
        _uv2.append(Vector2(kind,0.))
    _idx.append_array(PackedInt32Array([i,i+1,i+2,i,i+2,i+3]))

func _block(x: float, z: float, w: float, d: float, bottom: float, top: float, kind: float, taper := 0.0) -> void:
    var lower := []
    var upper := []
    for p in [Vector2(-.5,-.5),Vector2(.5,-.5),Vector2(.5,.5),Vector2(-.5,.5)]:
        lower.append(Vector3(x+p.x*w,bottom,z+p.y*d))
        upper.append(Vector3(x+p.x*w*(1.-taper*.4),top,z+p.y*d*(1.-taper)))
    for i in 4:
        var j := (i+1)%4
        _quad(lower[i],lower[j],upper[j],upper[i],kind,.72 if i%2==0 else .61)
    _quad(upper[0],upper[1],upper[2],upper[3],kind,1.)

func _surface(mesh: ArrayMesh, idx: int) -> void:
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = _v
    arrays[Mesh.ARRAY_TEX_UV] = _uv
    arrays[Mesh.ARRAY_TEX_UV2] = _uv2
    arrays[Mesh.ARRAY_INDEX] = _idx
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
    mesh.surface_set_material(idx,_materials[idx])
    _v.clear()
    _uv.clear()
    _uv2.clear()
    _idx.clear()

func _vehicle(truck: bool) -> ArrayMesh:
    var mesh := ArrayMesh.new()
    var end := 1.74 if truck else 1.06
    if truck:
        _block(0.,0.,.88,3.46,.01,.19,1.)
        _block(0.,-.46,1.,2.51,.19,.9,0.)
        _block(0.,1.31,.93,.82,.19,.54,2.)
        _block(0.,1.27,.92,.77,.54,.73,1.,.24)
        _block(0.,1.21,.87,.54,.73,.79,2.)
    else:
        _block(0.,0.,.94,2.12,.01,.32,0.,.09)
        _block(0.,-.10,.85,1.43,.32,.55,1.,.36)
        _block(0.,-.10,.73,.87,.55,.60,0.)
    for j in [-1.,1.]:
        for side in [-1.,1.]:
            _block(side*.26,j*(end-.046),.32,.185,.18,.352,3. if j>0. else 4.)
    _surface(mesh,0)
    var h := 0.75 if truck else 0.53
    for j in [-1.,1.]:
        var a: float = (end-1.2)*j
        var b: float = (end+3.2)*j
        _quad(Vector3(-1.9,h,a), Vector3(1.9,h,a), Vector3(1.9,h,b), Vector3(-1.9,h,b),
              1. if j>0. else 0.,j*end,true)
    _surface(mesh,1)
    return mesh
