shader_type spatial;
// Pedra aparelhada: blocos desencontrados, cada um com o seu tom, junta funda e escorridos da chuva.
uniform vec3 cor : source_color = vec3(1.0, 0.95, 0.84);
uniform vec2 bloco = vec2(0.46, 0.235);
uniform sampler2D grao : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grao_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = UV / bloco;
	float fila = floor(p.y);
	p.x += 0.5 * mod(fila, 2.0) + h(vec2(fila, 3.0)) * 0.3;
	vec2 id = vec2(floor(p.x), fila), f = fract(p);
	vec2 d = min(f, 1.0 - f) * bloco;
	float lado = min(d.x, d.y), larg = max(fwidth(UV.x) + fwidth(UV.y), 0.002);
	float junta = (1.0 - smoothstep(0.007, 0.007 + larg, lado)) * clamp(0.022 / larg, 0.3, 1.0);
	float r = h(id), r2 = h(id + 11.0);
	vec3 g = texture(grao, UV * 0.45 + r * 5.0).rgb;
	vec3 c = cor * mix(vec3(1.0), g / 0.55, 0.55) * (0.88 + 0.24 * r);
	c = mix(c, c * vec3(1.03, 0.92, 0.76), r2 * r2);
	float n = texture(ruido, UV * 0.21).r;
	float chuva = smoothstep(0.42, 0.85, texture(ruido, vec2(UV.x * 0.8, w.y * 0.07)).r) * 0.26;
	float limo = smoothstep(1.2, 0.1, w.y) * smoothstep(0.35, 0.7, n) * 0.5;
	c *= 1.0 - chuva * vec3(0.55, 0.62, 0.72);
	c = mix(c, vec3(0.16, 0.17, 0.10), limo * 0.55);
	ALBEDO = mix(c, c * vec3(0.30, 0.27, 0.24), junta) * COLOR.rgb;
	ROUGHNESS = 0.86;
	AO = COLOR.g;
	vec2 e = smoothstep(vec2(0.028), vec2(0.004), d) * sign(f - 0.5) * 0.35 * clamp(0.02 / larg, 0.0, 1.0);
	vec3 nm = texture(grao_n, UV * 0.45 + r * 5.0).xyz;
	NORMAL_MAP = vec3(nm.xy + vec2(e.x, -e.y) * 0.9, nm.z);
	NORMAL_MAP_DEPTH = 0.9;
}
