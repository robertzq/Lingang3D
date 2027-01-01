"""Run in Blender 5.2 in background. Bake cartographic shells, named collections and vertex paint."""
import bpy, sys, pickle, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1000.0
scene.unit_settings.length_unit='KILOMETERS'
groups={}
for nm in ['01   /   陆域与水系','02   /   路网与桥梁','03   /   功能片区','04   /   地图轮廓建筑','05   /   规划补充体块','06   /   城市地标','07   /   岸线景观','08   /   交通专题','09   /   展示机位']:
 c=bpy.data.collections.new(nm)
 scene.collection.children.link(c)
 groups[int(nm[:2])]=c
mat=bpy.data.materials.new('Lingang · 模型色')
mat.use_nodes=True
nodes=mat.node_tree.nodes
src=nodes.new('ShaderNodeVertexColor');src.layer_name='Paint';src.location=(-510,480)
shader=nodes.get('Principled BSDF')
mat.node_tree.links.new(src.outputs[0],shader.inputs['Base Color'])
shader.inputs['Roughness'].default_value=.78
mat.use_backface_culling=False
with open(R/'data/meshes.pickle','rb') as f: B=pickle.load(f)
def rgba(c):
 return [int(c[j:j+2],16)/255 for j in (1,3,5)]+[1.]
cache={}
for name,(verts,faces,colors) in B.items():
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(verts,[],faces);mesh.update()
 vc=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
 data=[]
 for f,c in zip(faces,colors):
    if c not in cache:cache[c]=rgba(c)
    data.extend(cache[c]*len(f))
 vc.data.foreach_set('color_srgb',data)
 mesh.color_attributes.active_color=vc
 mesh.materials.append(mat)
 ob=bpy.data.objects.new(name,mesh)
 idx=3 if name.startswith(('District','Seam')) else 4 if name.startswith('City') else 5 if name.startswith('Mass') else 6 if name.startswith('Icon') else 7 if name in ['Sail','Grove','CivicPlaza','Port_11','Islands'] else 8 if name.startswith('Route') else 2 if name in ['Street','Median','Avenue','Bridge','BridgeStripe','Pier','Lamps','Pylons','Footbridge'] else 1
 groups[idx].objects.link(ob)
 if name.startswith(('District','Seam','Mass','City')):
    ob['规划组团']=['环湖总部带','现代服务业开放区','滨海中央活力区','国际创新协同区','文旅宜居区','行政生活区','前沿科技产业区','洋山特殊综合保税区（芦潮港区域）','综合产业区','新兴产业区','城镇','其他'][int(name[-2:])]
 if name.startswith('Icon') and name[-1].isdigit():ob['地标']=__import__('json').loads((R/'checks/model.json').read_text(encoding='utf8'))['site'][int(name[4:])][0]
# Coordinates store km. Disable the viewport unit conversion during glTF transfer.
scene.unit_settings.scale_length=1
scene.unit_settings.system='NONE'
bpy.ops.export_scene.gltf(filepath=str(R/'godot/art/lingang.glb'),export_format='GLB',export_yup=True,export_normals=True,export_tangents=False,export_texcoords=False,export_vertex_color='ACTIVE',export_materials='EXPORT',export_animations=False,export_extras=True,export_apply=True)
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1000
groups[8].hide_viewport=True;groups[8].hide_render=True
for name,pos,aim,size in [('湖城', (3,-10,11),(-.61,.23,0),9.4),('新城',(-8,-22,34),(-8.9,2.4,0),30.6),
                      ('耀雪冰雪世界',(-4.35,1.94,.84),(-3.32,2.42,.06),.71),
                      ('海昌海洋公园',(-3.75,.34,1.38),(-3.41,1.68,.03),1.22)]:
 cam=bpy.data.cameras.new(name);cam.type='ORTHO';cam.ortho_scale=size
 obj=bpy.data.objects.new(name,cam);groups[9].objects.link(obj)
 obj.location=pos;obj.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 if name=='湖城':scene.camera=obj
sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.4;sun.angle=.19
light=bpy.data.objects.new('Sun',sun);groups[9].objects.link(light);light.rotation_euler=(.52,-.49,-.1)
world=bpy.data.worlds.new('Coastal light');world.color=(.57,.78,.82);scene.world=world
world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.64,.82,.88,1);bg.inputs[1].default_value=.78
for sc in bpy.data.screens:
 for ar in sc.areas:
    if ar.type=='VIEW_3D':
        sp=ar.spaces.active;sp.clip_start=.001;sp.clip_end=2000;sp.overlay.show_overlays=False
        sp.shading.color_type='VERTEX';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
        sp.region_3d.view_location=(-.65,.1,0);sp.region_3d.view_distance=7.8;sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
scene.render.resolution_x=1800;scene.render.resolution_y=1200
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'blender/Lingang.blend'),compress=True)

