shader_type spatial;
// Terreiro da arena do Douro: lajes de granito com uma barra e um medalhão de azulejo.
// A cor vem pintada de ferramentas/figuras/chao_douro.py; o relevo das lajes repete a cada 4 m e bate certo com ela.
uniform sampler2D azul : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ocre : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D relevo : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float lado = step(16.0, w.x);
	vec2 p = vec2(w.x - 17.0 * lado, w.z);
	float mip = max(0.0, log2(fwidth(w.x) * 136.0) - 0.4);
	vec3 c = lado < 0.5 ? textureLod(azul, p / vec2(15.0, 14.0), mip).rgb : textureLod(ocre, p / vec2(15.0, 14.0), mip).rgb;
	// onde há azulejo: barra a toda a volta e medalhão
	float beira = min(min(p.x, 15.0 - p.x), min(p.y, 14.0 - p.y));
	float roda = distance(p, vec2(mix(10.35, 4.65, lado), 7.0));
	float az = max(step(beira, 1.25), step(roda, 2.75));
	vec2 t = w.xz * 2.0, id = floor(t), f = fract(t);
	vec2 b = min(f, 1.0 - f);
	float larg = max(fwidth(t.x), 0.006);
	float junta = (1.0 - smoothstep(0.016, 0.016 + larg, min(b.x, b.y))) * clamp(0.034 / larg, 0.2, 1.0) * az;
	float r = h(id), r2 = h(id + 7.0), n = texture(ruido, w.xz * 0.13).r;
	c *= 1.0 - smoothstep(0.5, 0.8, n) * 0.12 * vec3(0.75, 0.88, 1.0);
	ALBEDO = mix(c, vec3(0.24, 0.21, 0.175), junta) * COLOR.rgb;
	vec3 a = texture(arm, w.xz * 0.25).rgb;
	ROUGHNESS = mix(a.g, mix(0.18 + 0.3 * n * r + r2 * 0.08, 0.95, junta), az);
	SPECULAR = 0.5;
	AO = COLOR.g * mix(a.r, 1.0, az);
	AO_LIGHT_AFFECT = 0.0;
	vec2 g = texture(relevo, w.xz * 0.25).xy * 2.0 - 1.0;
	vec2 inc = mix(vec2(g.x, -g.y) * 0.75, (vec2(r, r2) - 0.5) * 0.028, az);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(inc.x, 1.0, inc.y)), 0.0)).xyz);
}
