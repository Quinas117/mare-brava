shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;
// Vultos de peixes debaixo de água, em cardume. INSTANCE_CUSTOM: raio, voltas por segundo, fase e desvio para fora.
varying float some;
void vertex(){
	vec4 k = INSTANCE_CUSTOM;
	float a = TIME * k.y * TAU + k.z * TAU, s = sign(k.y);
	float rr = k.x + k.w + 0.18 * sin(TIME * 0.7 + k.z * 60.0);
	vec2 dir = vec2(-sin(a), cos(a)) * s;
	float ondula = sin(TIME * 7.0 + k.z * 80.0 - UV.x * 4.0) * 0.045 * (1.0 - UV.x);
	vec2 v = VERTEX.xz + vec2(0.0, ondula);
	VERTEX = vec3(v.x * dir.x - v.y * dir.y + cos(a) * rr, 0.0, v.x * dir.y + v.y * dir.x + sin(a) * rr);
	some = 0.75 + 0.25 * sin(k.z * 23.0 + TIME * 0.5);
}
void fragment(){
	float x = UV.x, y = abs(UV.y - 0.5) * 2.0;   // x: 0 cauda, 1 cabeça
	float corpo = 0.62 * sqrt(max(0.0, (x - 0.12) * (1.0 - x))) * 2.0;
	float cauda = step(x, 0.24) * (0.24 - x) * 3.0;
	float l = max(corpo * 1.05, cauda);
	ALBEDO = vec3(0.002, 0.022, 0.034);
	ALPHA = smoothstep(l, l - 0.22, y) * 0.75 * some;
}
