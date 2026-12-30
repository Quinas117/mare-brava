shader_type spatial;
// Chão pintado por ferramentas/figuras/chao_3_4.py: cor de cada lado e relevo. Serve a Serra e o Vulcão.
uniform sampler2D azul : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ocre : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform float rug = 0.7;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float lado = step(16.0, w.x);
	vec2 u = vec2(w.x - 17.0 * lado, w.z) / vec2(15.0, 14.0);
	ALBEDO = (lado < 0.5 ? texture(azul, u, -0.4).rgb : texture(ocre, u, -0.4).rgb) * COLOR.rgb;
	ROUGHNESS = rug + (texture(ruido, w.xz * 0.13).r - 0.5) * 0.3;
	AO = COLOR.g; AO_LIGHT_AFFECT = 0.0;
	vec2 g = texture(relevo, vec2(mix(u.x, 1.0 - u.x, lado), u.y)).xy * 2.0 - 1.0;
	g.x *= 1.0 - 2.0 * lado;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(g.x * 0.8, 1.0, -g.y * 0.8)), 0.0)).xyz);
}
