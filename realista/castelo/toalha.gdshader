shader_type spatial;
// Toalha da mesa do menu inicial: linho azul com duas barras e losangos dourados perto do tampo.
render_mode cull_disabled;
uniform sampler2D fio : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
void fragment(){ vec3 c = vec3(0.020,0.075,0.27); float d = UV.y;
	float m = abs(fract(UV.x*16.0)-0.5)*2.0; float y = (d-0.20)/0.022;
	float o = step(0.165,d)*step(d,0.170)+step(0.230,d)*step(d,0.235)+step(abs(y)+abs(m-0.5)*1.6,0.72)*step(0.16,abs(y)+abs(m-0.5)*1.6);
	o = clamp(o,0.0,1.0); if(d<0.003) o=0.0; ALBEDO = mix(c, vec3(0.72,0.47,0.15), o); ROUGHNESS = mix(0.9,0.5,o); METALLIC = o*0.5;
	NORMAL_MAP = texture(fio, UV*7.0).xyz; NORMAL_MAP_DEPTH = 0.5; RIM = 0.25; RIM_TINT = 0.8; }
