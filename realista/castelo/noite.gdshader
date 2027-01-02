shader_type spatial;
// Céu com estrelas, lua e mar, visto pelas janelas do menu inicial.
render_mode unshaded;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void fragment(){ vec2 u=UV; vec3 c=mix(vec3(0.16,0.22,0.42),vec3(0.015,0.03,0.10),smoothstep(0.62,0.1,u.y));
 vec2 g=u*vec2(150.,66.); float e=h(floor(g)); c+=step(0.975,e)*smoothstep(0.30,0.0,length(fract(g)-0.5))*0.9*h(floor(g)+3.);
 vec2 l=(u-vec2(0.330,0.535))*vec2(16.,7.); float d=length(l); c+=vec3(1.0,0.95,0.80)*(smoothstep(0.20,0.185,d)*1.6+0.10*exp(-d*2.0));
 if(u.y>0.62){ float y=(u.y-0.62); c=mix(vec3(0.05,0.10,0.20),vec3(0.01,0.03,0.07),y*4.); float w=sin(u.x*190.+sin(y*120.)*2.)*sin(y*330.); c+=vec3(0.8,0.78,0.6)*smoothstep(0.035+y*0.15,0.0,abs(u.x-0.330))*(0.35+0.25*w)*0.35;}
 ALBEDO=c;}
