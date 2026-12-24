shader_type spatial;
// Chão pintado à mão, em azulejos de meio metro: junta, inclinação e brilho próprios de cada peça.
// A cor do vértice traz a sombra de contacto já calculada (ferramentas/figuras/arena_jogo.py).
uniform sampler2D azul : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ocre : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 t = w.xz * 2.0, id = floor(t), f = fract(t);
	vec2 b = min(f, 1.0 - f);
	float lado = min(b.x, b.y);
	float larg = max(fwidth(t.x), 0.006);
	// a junta nunca fica mais fina do que um píxel: ao longe clareia em vez de piscar
	float junta = (1.0 - smoothstep(0.016, 0.016 + larg, lado)) * clamp(0.034 / larg, 0.2, 1.0);
	float r = h(id), r2 = h(id + 7.0);
	vec3 c = w.x < 16.0 ? textureLod(azul, vec2(w.x / 15.0, w.z / 14.0), max(0.0, log2(fwidth(w.x) * 136.0) - 0.4)).rgb
		: textureLod(ocre, vec2((w.x - 17.0) / 15.0, w.z / 14.0), max(0.0, log2(fwidth(w.x) * 136.0) - 0.4)).rgb;
	float n = texture(ruido, w.xz * 0.13).r, n2 = texture(ruido, w.xz * 0.9 + r).r;
	float sujo = smoothstep(0.10, 0.0, lado) * 0.16 + smoothstep(0.5, 0.8, n) * 0.12;
	c *= 1.0 - sujo * vec3(0.75, 0.88, 1.0);
	ALBEDO = mix(c, vec3(0.24, 0.21, 0.175), junta) * COLOR.rgb;
	ROUGHNESS = mix(0.16 + 0.30 * n2 * n + r2 * 0.08 + sujo * 0.7, 0.95, junta);
	SPECULAR = 0.55;
	AO = COLOR.g;
	AO_LIGHT_AFFECT = 0.0;
	vec2 inc = (vec2(r, r2) - 0.5) * 0.028;
	float perto = clamp(0.12 / larg, 0.0, 1.0);
	vec2 bisel = vec2(smoothstep(0.05, 0.015, f.x) - smoothstep(0.95, 0.985, f.x), smoothstep(0.05, 0.015, f.y) - smoothstep(0.95, 0.985, f.y)) * 0.4 * perto;
	vec2 onda = (vec2(texture(ruido, w.xz * 0.35).r, texture(ruido, w.zx * 0.35 + 0.5).r) - 0.5) * 0.06;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(inc.x - bisel.x + onda.x, 1.0, inc.y - bisel.y + onda.y)), 0.0)).xyz);
}
