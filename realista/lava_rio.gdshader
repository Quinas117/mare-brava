shader_type spatial;
// Lava que escorre pela encosta e nas crateras das ruínas. UV.x vai de margem a margem.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float a = texture(ruido, w.xz * 0.22 + vec2(0.0, w.y * 0.12)).r, b = texture(ruido, w.xz * 0.8 + w.y * 0.3 - TIME * 0.01).r;
	float m = 1.0 - abs(UV.x - 0.5) * 2.0;
	float q = m + (a - 0.5) * 1.3;
	if (q < 0.22) discard;
	float v = smoothstep(0.25, 0.95, q + (b - 0.5) * 0.9);
	ALBEDO = vec3(0.03, 0.02, 0.02);
	vec3 cor = mix(vec3(0.35, 0.008, 0.0), vec3(0.95, 0.10, 0.002), v);
	EMISSION = mix(cor, vec3(1.0, 0.42, 0.04), smoothstep(0.75, 1.0, v)) * (0.25 + 1.3 * v);
	ROUGHNESS = 0.9;
}
