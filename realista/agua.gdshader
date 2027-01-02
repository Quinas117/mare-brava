shader_type spatial;
// Mar encostado ao cais. O fundo (areia e limos) vê-se através da água: cada cor perde-se com a profundidade,
// o vermelho primeiro. Por cima, rede de luz, orla de espuma, vagas e centelhas do sol. Tudo opaco, numa só passagem.
uniform sampler2D onda : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform vec3 obstaculos[12];   // x, z e raio de rochas, estacas e barcos: a espuma contorna-os
uniform vec4 margens[6];       // terra à volta das duas ilhas: x e z mínimos, x e z máximos
// valores de origem: o mar do cais. Cada arena pode dar outros (scripts/arenas.gd)
uniform vec3 mar_raso = vec3(0.010, 0.150, 0.215);
uniform vec3 mar_fundo = vec3(0.003, 0.058, 0.125);
uniform vec3 leito = vec3(0.52, 0.53, 0.46);
uniform vec3 passagem = vec3(1.70, 0.46, 0.30);   // o que cada cor perde por metro de fundo
uniform float vagas = 1.0;
uniform float espumar = 1.0;
uniform float tarde = 0.0;   // 1 com o sol em baixo, um pouco mais nos gráficos máximos: a água escurece e as vagas apanham a cor dele
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float caixa(vec2 p, vec2 a, vec2 b){ vec2 d = max(a - p, p - b); return length(max(d, 0.0)); }
float rede(vec2 p){ // linhas finas onde dois ruídos se cruzam
	float a = texture(ruido, p + vec2(0.012, 0.006) * TIME).r, b = texture(ruido, p * 1.27 + vec2(0.4) - vec2(0.009, 0.011) * TIME).r;
	return pow(clamp(1.0 - abs(a - b) * 5.0, 0.0, 1.0), 4.0);
}
void fragment(){
	vec2 p = w.xz;
	vec3 a = texture(onda, p * 0.15 + vec2(0.01, 0.03) * TIME).xyz * 2.0 - 1.0;
	vec3 b = texture(onda, p.yx * 0.41 + vec2(-0.03, 0.02) * TIME).xyz * 2.0 - 1.0;
	vec3 g = texture(onda, p * 0.032 + vec2(0.004, 0.0) * TIME).xyz * 2.0 - 1.0;
	vec2 n = a.xy * 0.17 + b.xy * 0.10 + g.xy * 0.24;
	float r = texture(ruido, p * 0.21 + n * 0.10).r;
	float largo = texture(ruido, p * 0.018 + 0.3).r;
	float d = min(caixa(p, vec2(-0.36, -0.36), vec2(15.36, 14.36)), caixa(p, vec2(16.64, -0.36), vec2(32.36, 14.36)));
	for (int i = 0; i < 6; i++) d = min(d, caixa(p, margens[i].xy, margens[i].zw));
	float muro = d;
	float volta = 9.0;   // distância ao contorno do obstáculo mais perto; faz um anel, não um disco
	for (int i = 0; i < 12; i++) volta = min(volta, abs(distance(p, obstaculos[i].xy) - obstaculos[i].z * (0.55 + 0.7 * r)));
	// fundo: desce depressa a partir dos muros, com bancos de areia aqui e ali
	float fundo = 0.75 + 2.5 * smoothstep(0.0, 4.5, muro + (largo - 0.5) * 3.0) + 2.2 * smoothstep(5.0, 16.0, muro);
	vec2 q = p + n * min(fundo, 2.0) * 0.35;   // refração
	float limo = smoothstep(0.52, 0.66, texture(ruido, q * 0.055 + 0.7).r);
	vec3 chao = leito * (0.45 + 0.7 * texture(ruido, q * 0.31).r + 0.5 * texture(ruido, q.yx * 1.1).r);
	chao = mix(chao, vec3(0.05, 0.10, 0.08) * (0.6 + r), limo * 0.6);
	float luz = rede(q * 0.17);
	chao *= 0.72 + 1.9 * luz * exp(-fundo * 0.45);
	vec3 passa = exp(-fundo * passagem);
	vec3 mar = mix(mar_raso, mar_fundo, smoothstep(1.0, 4.5, fundo));
	vec3 c = chao * passa * 0.62 + mar * (1.0 - passa);
	// dorso das vagas: mais claro onde a água sobe para a luz
	float vaga = sin(p.y * 1.25 + p.x * 0.28 + (largo + r * 0.35) * 9.0 + TIME * 0.8);
	float aberto = smoothstep(0.8, 3.0, muro) * vagas;
	c += vec3(0.004, 0.050, 0.052) * smoothstep(0.1, 1.0, vaga) * aberto;
	c *= mix(vec3(1.0), vec3(0.95, 0.80, 0.98), min(tarde, 1.0));
	c += vec3(0.15, 0.060, 0.022) * tarde * (0.25 + 0.75 * smoothstep(-0.2, 1.0, vaga)) * smoothstep(0.35, 0.75, largo * 0.5 + r * 0.5) * smoothstep(0.3, 2.5, muro);
	n.y += cos(p.y * 1.25 + p.x * 0.28 + (largo + r * 0.35) * 9.0 + TIME * 0.8) * 0.07 * aberto;
	d += n.x * 0.5;
	volta += n.x * 0.4;
	// espuma: uma orla que vai e vem, renda atrás dela e cristas soltas ao largo
	float vai = 0.11 + 0.08 * sin(TIME * 0.9 + texture(ruido, p * 0.05).r * 14.0);
	float renda = rede(p * 0.33 + n * 0.2);
	float orla = smoothstep(vai + 0.10, vai - 0.02, d + (r - 0.5) * 0.22);
	float resto = renda * smoothstep(1.05, 0.1, d) * smoothstep(0.35, 0.6, r);
	float anel = smoothstep(0.20, 0.02, volta) * (0.30 + 0.5 * renda) * smoothstep(0.30, 0.55, r);
	float crista = smoothstep(0.90, 1.0, vaga) * smoothstep(0.60, 0.74, r) * aberto * smoothstep(0.25, 0.8, renda);
	float espuma = clamp(orla * (0.55 + 0.45 * r) + resto * 0.6 + anel + crista * 0.55, 0.0, 0.92) * espumar;
	ALBEDO = mix(c, mix(vec3(0.80, 0.85, 0.84), vec3(0.86, 0.74, 0.68), min(tarde, 1.0)), espuma);
	// centelhas: só as facetas viradas para o sol, a acender e a apagar
	float cent = texture(ruido, p * 1.9 + vec2(0.05, 0.02) * TIME).r * texture(ruido, p.yx * 2.3 - vec2(0.03, 0.05) * TIME).r;
	EMISSION = mix(vec3(1.0, 0.93, 0.78), vec3(1.6, 0.72, 0.28), min(tarde, 1.0)) * smoothstep(0.44, 0.56, cent) * smoothstep(-0.2, 0.9, vaga) * aberto * (1.0 - espuma) * clamp(0.03 / fwidth(p.x), 0.0, 1.0) * 0.9;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x, 1.0, n.y)), 0.0)).xyz);
	ROUGHNESS = mix(0.09, 0.7, espuma);
	SPECULAR = 0.5;
}
