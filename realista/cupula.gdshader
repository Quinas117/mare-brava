shader_type spatial;
// Escamas de barro vidrado. UV: uma unidade por escama, em largura e em altura.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	// cada fila tapa a de cima com uma ponta redonda, para baixo
	vec2 p = vec2(UV.x, UV.y);
	float fila = floor(p.y);
	vec2 id = vec2(0.0), q = vec2(0.0);
	for (int k = 1; k >= 0; k--) {
		float l = fila + float(k);
		float x = p.x + 0.5 * mod(l, 2.0);
		vec2 u = vec2(fract(x) - 0.5, p.y - l);   // u.y: 0 na base da fila
		float ponta = -0.42 + 1.15 * u.x * u.x * 1.9;
		if (k == 0 || u.y > ponta) { id = vec2(floor(x), l); q = vec2(u.x, u.y - ponta); if (u.y > ponta) break; }
	}
	float larg = max(fwidth(UV.y), 0.01), longe = clamp(0.30 / larg, 0.0, 1.0);
	float r = h(id), r2 = h(id + 5.0);
	float beira = smoothstep(0.16, 0.0, q.y) ;
	float sombra = smoothstep(0.75, 1.35, q.y);
	vec3 c = COLOR.rgb * (0.80 + 0.50 * r);
	c = mix(c, c * 1.5 + 0.02, beira * 0.55 * longe);
	c *= 1.0 - sombra * 0.6 * longe;
	float lixo = smoothstep(0.5, 0.85, texture(ruido, w.xz * 0.4 + w.y * 0.2).r);
	c = mix(c, vec3(0.16, 0.14, 0.11), lixo * 0.12);
	ALBEDO = c;
	ROUGHNESS = 0.20 + 0.22 * r2 + lixo * 0.3;
	SPECULAR = 0.6;
	NORMAL_MAP = vec3(0.5 + (q.x * 0.55 + (r - 0.5) * 0.16) * longe, 0.5 + (-0.10 + (r2 - 0.5) * 0.14 - beira * 0.25) * longe, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
}
