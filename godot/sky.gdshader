shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled,depth_draw_never;
#include "res://skyline.gdshaderinc"
varying vec3 dir;
void vertex(){dir=(MODEL_MATRIX*vec4(VERTEX,0.)).xyz;}
void fragment(){
    vec3 ray=normalize(dir);
    float el=max(.0,ray.y);
    vec3 c=sky_base(ray);
    float d=distance(ray,solar);
    float disc=1.-smoothstep(.029,.031,d);
    float up=smoothstep(-.06,.001,ray.y);
    c+=vec3(1.,.605,.23)*(.39*exp(-d*10.)+.5*exp(-d*42.))*up;
    c=mix(c,vec3(1.,.985,.799),disc*up);
    vec2 st=ray.xz/(.123+el)*vec2(1.58,1.05)+vec2(seconds*.0027,0.);
    float n=valnoise(st)*.5+valnoise(st*2.31)*.26+valnoise(st*5.89)*.16+valnoise(st*13.3)*.08;
    float cloud=smoothstep(.43,.73,n)*smoothstep(.015,.19,el);
    vec3 shade=mix(vec3(.12,.16,.31),vec3(.97,.985,1.),phase.x);
    shade=mix(shade,mix(vec3(.996,.653,.532),vec3(.352,.292,.474),smoothstep(.54,.86,n)),phase.y);
    c=mix(c,shade,cloud*.78);
    vec2 p=vec2(atan(ray.x,ray.z),asin(clamp(ray.y,-1.,1.)))*124.;
    float i=hash12(floor(p));
    c+=smoothstep(.985,1.,i)*(1.-smoothstep(.0,.14,length(fract(p)-.5)))*smoothstep(.02,.28,el)*(1.-max(phase.x,phase.y));
    float moon=distance(ray,normalize(vec3(.75,.24,.46)));
    c+=vec3(.71,.85,1.)*(.75*(1.-smoothstep(.017,.019,moon))+.12*exp(-moon*12.))*(1.-phase.x)*(1.-phase.y);
    c=mix(distant_haze(ray),c,smoothstep(.0,.048,ray.y));
    ALBEDO=clamp(c,0.,1.);
}
