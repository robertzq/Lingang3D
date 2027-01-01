shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
#include "res://skyline.gdshaderinc"
varying vec3 pos;
void vertex(){pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
    vec2 p=vec2(pos.x,-pos.z);
    vec3 ray=normalize(pos-CAMERA_POSITION_WORLD);
    vec3 c;
    if(cinematic){
        c=water_light(pos.xz,ray,0.);
        float fog=smoothstep(2.,29.,distance(pos,CAMERA_POSITION_WORLD));
        c=mix(c,distant_haze(ray),fog);
    }else{
        float s=smoothstep(-9.,5.,p.x*.55-p.y*.55);
        c=mix(vec3(.78,.883,.875),vec3(.409,.742,.83),s);
        c=mix(c,vec3(.055,.145,.235),phase.z*.82);
        c+=vec3(.09,.036,.013)*phase.y;
        vec2 coord=p*vec2(6.,20.)+vec2(seconds*.06,0.);
        float v=hash12(floor(coord));
        c+=step(.73,v)*(1.-smoothstep(.34,.5,length((fract(coord)-vec2(.5,v*.5+.25))*vec2(1.7,6.))))*.095;
    }
    ALBEDO=c;
}
