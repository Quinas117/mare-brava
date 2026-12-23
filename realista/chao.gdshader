shader_type spatial;
// Azulejos vidrados: uma peça por metro, com junta, pequena inclinação e gasto próprios.
uniform sampler2D azul : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ocre : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 id = floor(w.xz), f = fract(w.xz);
	vec2 b = min(f, 1.0 - f);
	float lado = min(b.x, b.y);
	float larg = max(fwidth(w.x), 0.004);
	float junta = 1.0 - smoothstep(0.012, 0.012 + larg, lado);
	float r = h(id), r2 = h(id + 7.0);
	vec3 a = texture(azul, w.xz * 0.5).rgb, o = texture(ocre, w.xz * 0.5).rgb;
	vec3 c = pow(w.x < 16.0 ? a : o, vec3(1.35)) * 0.86;
	float n = texture(ruido, w.xz * 0.11).r, n2 = texture(ruido, w.xz * 0.9 + r).r;
	c *= 0.86 + 0.16 * r;
	c = mix(c, c * vec3(1.0, 0.95, 0.86), r2 * 0.7);
	float sujo = smoothstep(0.42, 0.8, n) * 0.28 + smoothstep(0.06, 0.0, lado) * 0.22;
	c *= 1.0 - sujo * vec3(0.75, 0.85, 1.0);
	// ao longe cada lasca é mais pequena do que um píxel e só faria pontinhos: desaparece com a distância
	float lasca = smoothstep(0.75, 0.80, n2 + smoothstep(0.09, 0.0, lado) * 0.28) * (1.0 - smoothstep(0.006, 0.016, larg));
	c = mix(c, vec3(0.50, 0.33, 0.22), lasca * 0.8);
	ALBEDO = mix(c, vec3(0.20, 0.18, 0.155), junta);
	ROUGHNESS = mix(0.13 + 0.25 * n2 * n + sujo * 0.6, 0.92, max(junta, lasca));
	SPECULAR = 0.55;
	vec2 inc = (vec2(r, r2) - 0.5) * 0.022;
	vec2 bisel = vec2(smoothstep(0.03, 0.01, f.x) - smoothstep(0.97, 0.99, f.x), smoothstep(0.03, 0.01, f.y) - smoothstep(0.97, 0.99, f.y)) * 0.35;
	vec2 onda = (vec2(texture(ruido, w.xz * 0.35).r, texture(ruido, w.zx * 0.35 + 0.5).r) - 0.5) * 0.05;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(inc.x - bisel.x + onda.x, 1.0, inc.y - bisel.y + onda.y)), 0.0)).xyz);
}
