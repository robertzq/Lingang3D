shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
uniform float lights=0.;
uniform float span=5.;
uniform bool cinema=false;
varying vec3 data;
varying float fade;
void vertex(){
    data=INSTANCE_CUSTOM.xyz;
    vec4 p=MODELVIEW_MATRIX*vec4(0.,0.,0.,1.);
    fade=cinema?1.-smoothstep(4.,13.,-p.z):1.;
    float radius=data.x<.1?.032:.050;
    radius*=mix(.9,1.33,data.y);
    float dist=cinema?-p.z:span;
    float sz=clamp(max(radius,.009*dist),.017,.139);
    p.xy+=VERTEX.xy*sz;
    p.z+=.002;
    POSITION=PROJECTION_MATRIX*p;
}
void fragment(){
    float d=length(UV-.5)*2.;
    float aura=exp(-d*4.56)*.73;
    float core=(1.-smoothstep(.042,.182,d))*1.44;
    vec3 warm=mix(vec3(1.,.404,.117),vec3(1.,.732,.437),data.y);
    if(data.x>1.5)warm=vec3(1.,.663,.344);
    ALBEDO=warm;
    ALPHA=fade*lights*max(0.,aura+core)*smoothstep(.0,.23,lights-data.y*.16);
}
