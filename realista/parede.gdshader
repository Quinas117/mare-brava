shader_type spatial;
// Reboco caiado ou azulejo de parede, com escorridos e humidade em baixo.
uniform vec3 cor : source_color = vec3(0.86, 0.84, 0.79);
uniform sampler2D azulejo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool vidrado = false;
uniform sampler2D relevo : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float n = texture(ruido, UV * 0.23).r, g = texture(ruido, vec2(UV.x * 0.9, w.y * 0.08)).r;
	float suj = smoothstep(0.45, 0.85, g) * 0.35 + smoothstep(1.3, 0.2, w.y) * smoothstep(0.3, 0.7, n) * 0.45;
	if (vidrado) {
		vec2 u = UV * 3.6; vec2 f = min(fract(u), 1.0 - fract(u));
		float j = 1.0 - smoothstep(0.02, 0.02 + fwidth(u.x) + fwidth(u.y), min(f.x, f.y));
		AO = COLOR.g;
		ALBEDO = COLOR.rgb * mix(texture(azulejo, u * 0.5).rgb * (0.92 - suj * 0.4), vec3(0.4, 0.38, 0.34), j * 0.8);
		ROUGHNESS = mix(0.16, 0.8, j); 
	} else {
		AO = COLOR.g;
		ALBEDO = COLOR.rgb * cor * (1.0 - suj * vec3(0.55, 0.62, 0.72)) * (0.93 + 0.12 * n);
		ROUGHNESS = 0.92;
		NORMAL_MAP = texture(relevo, UV * 0.55).xyz;
		NORMAL_MAP_DEPTH = 0.55;
	}
}
