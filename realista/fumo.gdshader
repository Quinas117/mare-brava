shader_type spatial;
// Fumo das fumarolas e do cone: folhas viradas para a câmara que sobem, crescem e se desfazem.
// INSTANCE_CUSTOM: tamanho, fase, voltas por segundo e claridade (0 fumo escuro, 1 vapor).
render_mode unshaded, depth_draw_never, shadows_disabled, cull_disabled;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 x;
void vertex(){
	vec4 v = INSTANCE_CUSTOM;
	float k = fract(TIME * v.z + v.y);
	float s = fract(v.y * 7.31);
	vec3 c = MODEL_MATRIX[3].xyz + v.x * vec3(k * 0.7 + sin(s * 40.0) * 0.25 * k, k * 2.6, cos(s * 25.0) * 0.2 * k);
	vec3 o = (VIEW_MATRIX * vec4(c, 1.0)).xyz + vec3((UV - 0.5) * v.x * (0.5 + 1.6 * k), 0.0);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(o, 1.0)).xyz;
	x = vec3(k, s, v.w);
}
void fragment(){
	vec2 p = (UV - 0.5) * 2.0;
	float n = texture(ruido, UV * 0.4 + vec2(x.y * 5.0, x.y * 3.0 - TIME * 0.02)).r;
	float a = smoothstep(1.0, 0.1, length(p) + (0.5 - n) * 0.9) * smoothstep(1.0, 0.8, length(p));
	ALBEDO = mix(vec3(0.030, 0.022, 0.022), vec3(0.80, 0.84, 0.88), x.z) * (0.8 + 0.4 * n);
	ALPHA = a * smoothstep(0.0, 0.12, x.x) * (1.0 - x.x) * mix(0.75, 0.32, x.z);
}
