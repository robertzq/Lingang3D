// All positions are km. Phase stores daylight, golden hour, artificial lighting, and time of day.
uniform vec4 phase=vec4(1.,0.,0.,12.);
uniform vec3 solar=vec3(-1.,.1,0.);
uniform float seconds=0.;
uniform bool cinematic=false;
float hash12(vec2 p) {
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float valnoise(vec2 p){
    vec2 f=fract(p);
    vec2 i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1)),f.x),f.y);
}
vec3 distant_haze(vec3 ray) {
    float dr=clamp(dot(ray,solar),0.,1.);
    vec3 horizon=mix(vec3(.112,.164,.277),vec3(.77,.868,.902),phase.x);
    return mix(horizon,mix(vec3(.911,.516,.49),vec3(1.,.752,.491),pow(dr,6.)),phase.y);
}
vec3 sky_base(vec3 ray) {
    float up=max(0.,ray.y);
    float dr=max(0.,dot(ray,solar));
    vec3 top=mix(vec3(.015,.032,.098),vec3(.133,.467,.731),phase.x);
    top=mix(top,vec3(.136,.239,.536),phase.y);
    vec3 upper=mix(distant_haze(ray),top,1.-exp(-up*6.6));
    vec3 band=vec3(1.,.52,.49)*exp(-abs(ray.y-.075)*12.)*.30;
    upper+=phase.y*band*vec3(.66,.34,.65);
    return upper+vec3(1.,.49,.161)*pow(dr,23.)*phase.y*.20;
}
vec3 water_light(vec2 p,vec3 rd,float inland){
    float t=seconds;
    vec2 wind=normalize(vec2(-1.,-.26));
    vec2 side=vec2(-wind.y,wind.x);
    vec2 fine=vec2(dot(p,side)*56.,dot(p,wind)*317.);
    float ripple=valnoise(fine+vec2(t*.8,t*2.));
    float wide=valnoise(p*vec2(18.,48.)+vec2(t*.56,t*.68));
    float wave=(ripple*.64+wide*.36)-.5;
    vec3 reflect_dir=vec3(rd.x,abs(rd.y+wave*.18),rd.z);
    vec3 sky=sky_base(normalize(reflect_dir));
    vec3 base=mix(vec3(.021,.085,.165),mix(vec3(.06,.449,.57),vec3(.106,.575,.677),inland),phase.x);
    base=mix(base,vec3(.155,.203,.348),phase.y);
    vec3 col=mix(base,sky,clamp(pow(1.-abs(rd.y),3.)*.88+.14+wave*.185,0.,1.));
    col+=(wave*.071+smoothstep(.79,.91,ripple)*.07)*(.43+.57*phase.x);
    // A wind-broken specular path follows the azimuth of the sun.
    float off=length(normalize(rd.xz+.00001)-normalize(solar.xz+vec2(.00001)));
    float glint=exp(-off*(8.+20.*abs(rd.y)))*smoothstep(-.095,.035,solar.y)*(.175+.83*phase.y);
    float mask=smoothstep(.34,.81,ripple+.31*wide);
    col+=vec3(1.,.615,.21)*glint*(.32+1.18*mask+wave*1.33);
    col+=vec3(1.,.84,.54)*glint*glint*mask;
    return col;
}
