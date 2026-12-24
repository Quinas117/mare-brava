shader_type spatial;
render_mode cull_disabled;
uniform sampler2D malha_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D malha_h : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D emblema : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D numero : filter_linear_mipmap_anisotropic;
uniform bool calcao = false;
uniform vec3 equipa = vec3(0.016, 0.062, 0.33);
#include "ruido.gdshaderinc"

void fragment(){
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	float yy = UV2.x, frente = COLOR.r;
	float gola = COLOR.g * 0.05, ba = COLOR.b * 0.05;
	vec3 azul = equipa, branco = vec3(0.74, 0.75, 0.77);
	float aa = fwidth(p.y) + 0.0004;
	vec3 c; float rel = 1.0; float canelado = 0.0;
	#define FAIXA(a, b) (smoothstep(a - aa, a + aa, p.y) * (1.0 - smoothstep(b - aa, b + aa, p.y)))
	if (!calcao) {
		float l = max(FAIXA(1.17, 1.245), FAIXA(1.03, 1.10)) * (1.0 - step(0.245, abs(p.x)));
		c = mix(azul, branco, l);
		canelado = 1.0 - smoothstep(0.0135, 0.0145, gola);
		c = mix(c, branco, canelado);
		float punho = (1.0 - smoothstep(0.015, 0.016, ba)) * step(0.245, abs(p.x));
		c = mix(c, branco, punho);
		vec2 e = (p - vec2(0.078, 1.335)) / 0.066 + 0.5;
		e.y = 1.0 - e.y;
		if (frente > 0.5 && all(greaterThan(e, vec2(0.0))) && all(lessThan(e, vec2(1.0)))) {
			vec4 t = texture(emblema, e);
			c = mix(c, t.rgb, t.a); rel *= 1.0 - 0.8 * t.a;
		}
	} else {
		c = branco;
		float lado = smoothstep(0.017 + aa, 0.017, abs(yy + 0.012)) * step(0.1, abs(p.x));
		c = mix(c, azul, lado);
		c = mix(c, azul, 1.0 - smoothstep(0.010, 0.0108, ba));
		vec2 e = (p - vec2(0.148, 0.665)) / 0.085 + 0.5;
		e.y = 1.0 - e.y;
		if (frente > 0.5 && all(greaterThan(e, vec2(0.0))) && all(lessThan(e, vec2(1.0))))
			c = mix(c, azul, smoothstep(0.4, 0.6, texture(numero, e).r));
	}
	// costuras: pesponto duplo junto à bainha e à gola
	float pesp = 0.0;
	for (int i = 0; i < 2; i++) {
		float o = 0.0175 + 0.0035 * float(i);
		pesp = max(pesp, 1.0 - smoothstep(0.0003, 0.0008, abs(ba - o)));
		if (!calcao) pesp = max(pesp, 1.0 - smoothstep(0.0003, 0.0008, abs(gola - o)));
	}
	c *= 1.0 - 0.28 * pesp * (0.55 + 0.45 * step(0.35, fract((p.x + yy + p.y) * 260.0)));
	float suor = fbm(p * 14.0);
	vec2 uvm = vec2(p.x + yy, p.y) * 80.0;
	c *= 0.90 + 0.14 * texture(malha_h, uvm).r;
	c *= 0.95 + 0.10 * suor;
	ALBEDO = c * mix(0.4, 1.0, COLOR.a);
	AO = COLOR.a;
	vec3 n = texture(malha_n, uvm).xyz * 2.0 - 1.0;
	n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
	float cn = cos((atan(p.x, -(yy + 0.027))) * 230.0) * canelado;
	n.x = mix(n.x, cn * 0.7, canelado);
	NORMAL_MAP = normalize(vec3(n.xy, max(n.z, 0.3))) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 0.45 * rel;
	ROUGHNESS = 0.68;
	SPECULAR = 0.30;
	RIM = 0.25; RIM_TINT = 0.7;
	BACKLIGHT = c * 0.06;
}
