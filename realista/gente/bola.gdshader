shader_type spatial;
uniform sampler2D couro : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 centros[32];
uniform vec3 equipa = vec3(0.018, 0.055, 0.28); // cor dos pentágonos
varying vec3 o; varying vec3 on;
#include "ruido.gdshaderinc"

void campo(vec3 d, out float junta, out bool penta){
	float a = -9.0, b = -9.0; int ia = 0;
	for (int i = 0; i < 32; i++){
		float h = dot(d, centros[i]) * (i < 12 ? 1.0 : 0.9713);  // pentágonos mais pequenos do que hexágonos
		h = i < 12 ? dot(d, centros[i]) - 0.9393 : dot(d, centros[i]) - 0.9149;
		h = i < 12 ? h / 1.0 : h;
		if (h > a) { b = a; a = h; ia = i; } else if (h > b) b = h;
	}
	junta = a - b; penta = ia < 12;
}
void vertex(){ o = VERTEX; }
void fragment(){
	vec3 d = normalize(o - vec3(0.0));
	float j; bool pt; campo(d, j, pt);
	float e = 0.0012;
	vec3 t1 = normalize(cross(d, vec3(0.31, 0.9, 0.2))), t2 = cross(d, t1);
	float j1, j2; bool x;
	campo(normalize(d + t1 * e), j1, x); campo(normalize(d + t2 * e), j2, x);
	#define PERFIL(v) (0.010 * smoothstep(0.0, 0.055, v) + 0.012 * smoothstep(0.0, 0.014, v))
	vec2 g = vec2(PERFIL(j1) - PERFIL(j), PERFIL(j2) - PERFIL(j)) / e;
	vec3 n = normalize(d - (t1 * g.x + t2 * g.y) * 0.9);
	vec3 ck = texture(couro, vec2(atan(d.x, d.z) * 1.6, d.y * 5.0)).xyz * 2.0 - 1.0;
	n = normalize(n + (t1 * ck.x + t2 * ck.y) * 0.22);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(n, 0.0)).xyz);
	vec3 c = pt ? equipa : vec3(0.74, 0.735, 0.71);
	float suj = fbm(d.xy * 9.0 + d.z * 6.0);
	c = mix(c, vec3(0.42, 0.34, 0.24), smoothstep(0.50, 0.80, suj) * 0.22);
	c *= mix(0.35, 1.0, smoothstep(0.0, 0.010, j));
	ALBEDO = c; ROUGHNESS = 0.38 + suj * 0.2; SPECULAR = 0.5; CLEARCOAT = 0.3; CLEARCOAT_ROUGHNESS = 0.25;
}
