shader_type spatial;
render_mode cull_disabled;
// Panos, bandeirolas, velas, bandeiras e folhas ao vento. A cor vem dos vértices.
// UV.x diz quão solto está cada ponto (0 preso, 1 solto); 'geral' mexe tudo por igual.
uniform vec3 cor : source_color = vec3(1.0);
uniform vec3 costas : source_color = vec3(0.4);   // luz que atravessa
uniform float solto = 0.0;
uniform float geral = 0.0;
uniform float ritmo = 3.0;
uniform float rugoso = 0.85;
void vertex(){
	vec3 m = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float rajada = 0.65 + 0.35 * sin(TIME * 0.7 - m.x * 0.25);
	float f = TIME * ritmo - m.x * 1.7 - m.y * 1.1 + m.z * 0.9;
	vec3 vai = vec3(0.35 * sin(f * 1.3), 0.30 * sin(f * 0.9 + 1.0), sin(f)) * rajada * (geral + solto * abs(UV.x));
	VERTEX += (vec4(vai, 0.0) * MODEL_MATRIX).xyz / max(0.01, dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz));
}
void fragment(){
	ALBEDO = COLOR.rgb * cor;
	BACKLIGHT = costas;
	ROUGHNESS = rugoso;
	SPECULAR = 0.3;
}
