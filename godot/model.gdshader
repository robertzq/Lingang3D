shader_type spatial;
render_mode cull_disabled, specular_disabled, diffuse_lambert;
#include "res://skyline.gdshaderinc"
uniform int style=0;
uniform int category=0;
uniform float emphasis=0.;
uniform bool landmark=false;
uniform bool attraction=false;
varying vec3 xyz;
void vertex(){xyz=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
    vec3 col=pow(max(COLOR.rgb,vec3(.0002)),vec3(.454545));
    vec3 normal=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    vec3 ray=normalize(xyz-CAMERA_POSITION_WORLD);
    vec3 emit=vec3(0.);
    float top=abs(normal.y);
    float night=phase.z;
    if(category==1){
        float wall=1.-smoothstep(.1,.46,top);
        float along=abs(normal.x)>abs(normal.z)?xyz.z:xyz.x;
        float v=fwidth(xyz.y);
        vec2 tile=vec2(along*146.,xyz.y*119.);
        vec2 id=floor(tile);
        vec2 local=abs(fract(tile)-.5);
        float seed=hash12(id+floor(xyz.xz*13.));
        float window=(1.-smoothstep(.295,.43,local.x))*(1.-smoothstep(.25,.39,local.y));
        float lit=smoothstep(.71-night*.32,.87-night*.32,seed);
        window*=wall*smoothstep(.003,.016,xyz.y);
        float far=smoothstep(.001,.0065,v);
        vec3 lamp=mix(vec3(1.,.686,.319),vec3(1.,.892,.63),hash12(id*1.61));
        if(seed>.923)lamp=vec3(.563,.798,1.);
        vec3 pane=mix(vec3(.35,.51,.635),vec3(.19,.29,.429),night);
        float strip=1.-smoothstep(.0,.10,abs(fract(tile.y)-.5)-.29);
        
        vec3 paint=col;
        if(cinematic && !attraction){
            col=mix(col,vec3(.45,.566,.66),wall*.39);
            col=mix(col,pane,wall*strip*.30+window*.27);
            col=mix(col,vec3(.377,.415,.5),.21*top);
            float glint=pow(max(0.,dot(reflect(ray,normal),solar)),10.);
            emit+=vec3(1.,.501,.215)*(glint*.4+max(0.,dot(normal,solar))*.095)*phase.y;
        }
        float fade=mix(window*lit,wall*(.074+seed*.10),far);
        if(attraction){
            // Cold light on faceted glass, warm trim on the rides and roof mosaic.
            // Avoid projecting the residential window pattern on roofs and mountains.
            float blue=smoothstep(.07,.32,paint.b-paint.r);
            float warm=smoothstep(.62,.93,paint.r)*smoothstep(.16,.49,paint.r-paint.b);
            float pearl=smoothstep(.72,.94,min(paint.g,paint.b));
            float height=smoothstep(.003,.018,xyz.y);
            vec3 ice=vec3(.28,.72,1.)*(.13+.34*blue+.12*pearl);
            vec3 trim=vec3(1.,.35,.078)*warm*.84;
            vec3 glow=mix(ice,paint*.55+trim,warm);
            emit+=night*height*(glow+paint*.19+lamp*fade*.12);
            emit+=paint*phase.y*height*.19;
        }else{
            emit+=lamp*night*fade*(cinematic?1.01:.67);
        }
        if(landmark && !attraction){
            emit+=vec3(.97,.589,.296)*night*(.12+.11*top);
            emit+=vec3(.65,.76,1.)*night*.12*(1.-top);
        }
        if(!cinematic){
            if(style!=0 && !(style==6 && landmark))col=mix(col,vec3(.94,.96,.95),.45);
            if(style==1 || style==2)col=mix(col,vec3(.90,.91,.88),.43);
        }
    }
    if(category==2){
        if(cinematic)col=vec3(.555,.59,.523);
        else if(style!=0)col=style==2?vec3(.84,.87,.78):vec3(.87,.88,.84);
        else col=mix(col,vec3(.985,.947,.85),.10);
    }
    if(category==3){
        float r=length(xyz.xz);
        if(cinematic){
            emit=water_light(xyz.xz,ray,1.);
            // Lakefront reflections follow the line of sight to the circular shore.
            if(r<1.285){
                vec2 dr=normalize(ray.xz+.00001);
                float along=dot(xyz.xz,dr);
                float dist=sqrt(max(0.,1.665+along*along-r*r))-along;
                vec2 shore=xyz.xz+dr*dist;
                float phi=atan(shore.x,shore.y);
                float ripple=valnoise(vec2(phi*139.,dist*342.+seconds*2.8));
                float u=phi*45.+(ripple-.5)*1.49;
                float hi=hash12(vec2(floor(u),19.));
                float height=(.04+hi*.21)/max(.065,-ray.y);
                float ref=(1.-smoothstep(.0,height,dist))*(.51+.49*ripple);
                emit=mix(emit,vec3(.045,.123,.204),.53*ref);
                vec3 glow=hi>.82?vec3(.226,.681,1.):vec3(1.,.545,.209);
                emit+=glow*night*ref*pow(ripple,2.)*(.28+hi*.8);
                emit+=vec3(1.,.52,.20)*night*exp(-dist*8.)*pow(ripple,2.)*.75;
            }
            col=vec3(0.);
        }else{
            float edge=smoothstep(.80,1.34,r);
            col=mix(vec3(.128,.586,.706),vec3(.285,.764,.81),edge);
            col=mix(col,vec3(.281,.696,.78),smoothstep(1.3,1.32,r));
            emit+=vec3(.0,.08,.135)*night;
        }
    }
    if(category==4 && style==2)col*=vec3(.8,1.,.88);
    if(category==5){
        if(cinematic)col=vec3(.385,.404,.427);
        else if(style==1)col*=vec3(.89,.91,.93);
        emit+=vec3(.12,.087,.06)*night;
    }
    if(category==6)emit+=col*night*.61;
    if(emphasis<0.)col=mix(col,vec3(.84,.87,.83),-.52*emphasis);
    if(emphasis>0.)col=mix(col,vec3(1.,.98,.82),.09*emphasis);
    if(cinematic){
        float dist=distance(xyz,CAMERA_POSITION_WORLD);
        float haze=(1.-exp(-max(0.,dist-.96)*(.084+.037*phase.y)))*(.94-.48*night);
        haze=max(haze,smoothstep(8.,25.,dist));
        col*=1.-haze;
        emit=mix(emit,distant_haze(ray),haze);
    }else{
        emit+=col*night*.21;
    }
    ALBEDO=col;
    EMISSION=emit;
    ROUGHNESS=1.;
}
