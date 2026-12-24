shader_type spatial;
render_mode cull_disabled;
// Gaivotas em voo: cada uma dá a sua volta sozinha, sem código por imagem.
// INSTANCE_CUSTOM: raio, voltas por segundo (negativo roda ao contrário), fase e abertura da elipse. UV.x: distância da asa ao corpo.
void vertex(){
	vec4 k = INSTANCE_CUSTOM;
	float a = TIME * k.y * TAU + k.z * TAU, s = sign(k.y);
	float bate = smoothstep(-0.1, 0.5, sin(TIME * 0.55 + k.z * 37.0));   // bate as asas e depois plana
	float asa = abs(UV.x);
	VERTEX.y += asa * asa * (0.10 + (0.24 * sin(TIME * 9.0 + k.z * 50.0 - asa * 1.1)) * bate);
	VERTEX.x -= asa * 0.03;
	vec2 dir = normalize(vec2(-sin(a), cos(a) * k.w)) * s;   // x, z
	float inc = 0.38 * s;   // inclina-se para dentro da volta
	vec3 v = VERTEX;
	v.yz = mat2(vec2(cos(inc), sin(inc)), vec2(-sin(inc), cos(inc))) * v.yz;
	VERTEX = vec3(v.x * dir.x - v.z * dir.y, v.y, v.x * dir.y + v.z * dir.x) * 1.25
		+ vec3(cos(a) * k.x, 0.5 * sin(TIME * 0.4 + k.z * 9.0), sin(a) * k.x * k.w);
	NORMAL = vec3(0.0, 1.0, 0.0) * 0.6 + vec3(NORMAL.x * dir.x - NORMAL.z * dir.y, NORMAL.y, NORMAL.x * dir.y + NORMAL.z * dir.x) * 0.6;
}
void fragment(){
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.8;
	BACKLIGHT = vec3(0.12);
}
