shader_type spatial;
// Nevoeiro do Dom Sebastião e vapor do molho: folhas viradas para a câmara, com ruído a correr, numa só peça.
// VERTEX é o centro de cada folha, UV o canto e COLOR.r um número ao acaso.
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform vec3 cor : source_color = vec3(0.90, 0.94, 0.97);
uniform float tam = 1.0;
uniform float k = 0.0;        // 0 a 1: vida desta nuvem
uniform float forca = 1.0;
uniform float sobe = 0.4;
varying float s;
void vertex(){
	s = COLOR.r;
	float abre = 0.55 + 0.75 * (1.0 - pow(1.0 - k, 3.0));
	vec3 c = (MODEL_MATRIX * vec4(VERTEX * vec3(abre, 1.0, abre), 1.0)).xyz + vec3(0.0, sobe * k * (0.5 + s), 0.0);
	vec2 q = (UV - 0.5) * tam * (0.75 + 0.5 * s) * abre;
	vec3 v = (VIEW_MATRIX * vec4(c, 1.0)).xyz;
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(v + vec3(q, 0.0), 1.0)).xyz;
}
void fragment(){
	vec2 p = (UV - 0.5) * 2.0;
	float n = texture(ruido, UV * 0.45 + vec2(s * 7.3 + TIME * 0.05, s * 3.1 - TIME * 0.03)).r * 0.65 + texture(ruido, UV * 1.2 + vec2(s * 2.7 - TIME * 0.07, s)).r * 0.35;
	float a = smoothstep(1.0, 0.15, length(p) + (0.5 - n) * 1.1) * smoothstep(1.0, 0.8, length(p));
	ALBEDO = cor * (0.86 + 0.28 * n);
	ALPHA = a * forca * smoothstep(0.0, 0.14, k) * (1.0 - smoothstep(0.45, 1.0, k));
}
