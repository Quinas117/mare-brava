shader_type spatial;
// Terreiro da arena do Douro: lajes de xisto com a risca de cada equipa e um cacho de uvas a cal.
// A cor vem pintada de ferramentas/figuras/chao_douro.py; o relevo repete a cada 7,5 x 7 m e bate certo com ela.
uniform sampler2D azul : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ocre : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float lado = step(16.0, w.x);
	vec2 p = vec2(w.x - 17.0 * lado, w.z);
	float mip = max(0.0, log2(fwidth(w.x) * 136.0) - 0.4);
	vec3 c = lado < 0.5 ? textureLod(azul, p / vec2(15.0, 14.0), mip).rgb : textureLod(ocre, p / vec2(15.0, 14.0), mip).rgb;
	ALBEDO = c * COLOR.rgb;
	ROUGHNESS = 0.62 + (texture(ruido, w.xz * 0.13).r - 0.5) * 0.3;
	SPECULAR = 0.5;
	AO = COLOR.g;
	AO_LIGHT_AFFECT = 0.0;
	// o lado laranja é o espelho do azul, por isso o relevo também
	vec2 g = texture(relevo, vec2(mix(p.x, 15.0 - p.x, lado), p.y) / vec2(7.5, 7.0)).xy * 2.0 - 1.0;
	g.x *= 1.0 - 2.0 * lado;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(g.x * 0.8, 1.0, -g.y * 0.8)), 0.0)).xyz);
}
