shader_type spatial;
// Roupa, couro, metal, madeira e escamas das figuras.
// COLOR.rgb: tinta (guardada em raiz quadrada, para os tons escuros não perderem passos); COLOR.a: sombra própria.
// UV2.x: parte com a cor da equipa; UV2.y (no Blender): brilho a mais, para contas, linhas de ouro e molhado.
render_mode cull_disabled;
uniform sampler2D cor : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rel : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fio : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float fio_escala = 0.0;
uniform float fio_forca = 0.4;
uniform float rugosidade = 0.8;
uniform float metal = 0.0;
uniform bool chave = false;
uniform float pelo = 0.0;
uniform float brasa = 0.0; // luz própria: olhos do Adamastor, faróis
uniform vec3 equipa = vec3(0.016, 0.062, 0.33);
void fragment(){
	vec3 c = texture(cor, UV).rgb * COLOR.rgb * COLOR.rgb;
	float eq = UV2.x;
	if (chave) eq = max(eq, smoothstep(0.25, 0.55, (c.b - c.r) / (c.b + 0.001))); // na textura, o azul vivo é a cor da equipa
	float l = max(c.r, max(c.g, c.b));
	if (chave) { // nas beiras do desenho sobra azul da textura: passa também para a cor da equipa, senão fica roxo no laranja
		float x = max(0.0, c.b - c.g);
		c = vec3(c.r, c.g, c.b - x) + equipa * 1.25 * x;
	}
	c = mix(c, equipa * l * 1.25, eq);
	float br = 1.0 - UV2.y;
	ALBEDO = c * mix(0.3, 1.0, COLOR.a);
	AO = COLOR.a;
	vec2 n = texture(rel, UV).xy * 2.0 - 1.0;
	if (fio_escala > 0.0) n += (texture(fio, UV * fio_escala).xy * 2.0 - 1.0) * fio_forca;
	NORMAL_MAP = normalize(vec3(n, 1.0)) * 0.5 + 0.5;
	ROUGHNESS = clamp(rugosidade * (1.0 - 0.65 * br), 0.05, 1.0);
	METALLIC = metal;
	SPECULAR = 0.4;
	EMISSION = c * brasa;
	RIM = pelo; RIM_TINT = 0.7;
}
