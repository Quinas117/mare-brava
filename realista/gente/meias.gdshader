shader_type spatial;
uniform vec3 equipa = vec3(0.016, 0.062, 0.33);
#include "ruido.gdshaderinc"

void fragment(){
	float y = 1.0 - UV.y;
	vec3 azul = equipa, branco = vec3(0.72, 0.73, 0.75);
	float aa = fwidth(y) + 0.0003;
	float f = smoothstep(0.418 - aa, 0.418 + aa, y);
	f = max(f, smoothstep(0.385 - aa, 0.385 + aa, y) * (1.0 - smoothstep(0.397 - aa, 0.397 + aa, y)));
	vec3 c = mix(branco, azul, f);
	float r = cos(UV.x / 0.055 * 95.0);
	float vis = clamp(1.0 - fwidth(UV.x / 0.055 * 95.0) * 0.4, 0.0, 1.0);
	c *= 0.90 + 0.10 * r * vis;
	c *= 0.94 + 0.12 * fbm(UV * 300.0);
	ALBEDO = c; ROUGHNESS = 0.92; SPECULAR = 0.2; RIM = 0.3; RIM_TINT = 0.8;
	NORMAL_MAP = normalize(vec3(sin(UV.x / 0.055 * 95.0) * 0.55 * vis, sin(y * 3800.0) * 0.2 * vis, 1.0)) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 0.6;
}
