shader_type canvas_item;
// Maré vista de cima, que entra pela esquerda do ecrã. Serve de fundo a todos os menus.

uniform float cobertura = 0.45;   // parte do ecrã tapada pela água
uniform float agitacao = 0.0;     // 0 mar calmo, 1 mar bravo
uniform float fase = 0.0;
uniform vec4 fundo : source_color;
uniform vec4 baixio : source_color;
uniform vec4 espuma : source_color;

float acaso(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float ruido(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(acaso(i), acaso(i + vec2(1.0, 0.0)), f.x), mix(acaso(i + vec2(0.0, 1.0)), acaso(i + vec2(1.0, 1.0)), f.x), f.y);
}

float rebentacao(float y, float t) {
	float larga = sin(y * 3.1 + t * 0.7) * 0.6 + sin(y * 6.7 - t * 0.9) * 0.4;
	float curta = ruido(vec2(y * 7.0, t * 0.7)) - 0.5 + (ruido(vec2(y * 19.0, t * 1.3)) - 0.5) * 0.45;
	return larga * mix(0.008, 0.026, agitacao) + curta * mix(0.012, 0.066, agitacao);
}

void fragment() {
	vec2 q = vec2(UV.x * 1.7778, UV.y);
	// distância à beira da água: positiva dentro dela
	float onde = cobertura + 0.03 * agitacao;  // mar bravo sobe mais, para não chegar ao texto
	float d = onde + rebentacao(UV.y, fase) - UV.x;
	float d2 = onde - 0.03 - 0.02 * agitacao + rebentacao(UV.y + 3.7, fase * 0.8 - 1.2) - UV.x;
	float fio = fwidth(UV.x) * 1.5;
	float dentro = smoothstep(-fio, fio, d);

	vec2 v = q + (vec2(ruido(q * 3.0 + fase * 0.05), ruido(q * 3.0 + 9.0)) - 0.5) * 0.35;
	float malha = ruido(v * 5.0 + vec2(fase * 0.16, fase * 0.10)) * 0.65 + ruido(v * 13.0 - vec2(fase * 0.22, 0.0)) * 0.35;
	float veio = smoothstep(0.075, 0.0, abs(malha - 0.5));
	float raso = exp(-max(d, 0.0) * 13.0);
	vec3 cor = mix(fundo.rgb, baixio.rgb, raso * 0.8 + 0.06 * malha);
	cor += espuma.rgb * veio * (0.014 + 0.14 * raso);

	// renda de espuma na beira e o rasto da onda anterior: malhas finas que se desfazem para dentro
	vec2 w = q + (vec2(ruido(q * 9.0), ruido(q * 9.0 + 17.0)) - 0.5) * 0.09;
	float fio_a = abs(ruido(w * 24.0 + vec2(-fase * 0.35, fase * 0.12)) - 0.5);
	float fio_b = abs(ruido(w * 47.0 - vec2(fase * 0.25, 0.0)) - 0.5);
	float larg = mix(0.030, 0.062, agitacao);
	float perto = 1.0 - smoothstep(0.0, larg, d);
	float renda = max(smoothstep(0.16 * perto, 0.02 * perto, fio_a), 0.8 * smoothstep(0.13 * perto, 0.02 * perto, fio_b)) * smoothstep(0.0, 0.35, perto);
	float crista = 1.0 - smoothstep(0.004, 0.004 + mix(0.006, 0.014, agitacao) * (0.6 + 2.0 * fio_a), d);
	float faixa = 1.0 - smoothstep(0.0, larg * 0.45, abs(d2));
	float rasto = faixa * smoothstep(0.10 * faixa, 0.01, fio_a) * 0.5;
	float branca = max(crista, renda * 0.85);
	cor = mix(cor, vec3(0.93, 0.98, 0.97), clamp(max(branca, rasto), 0.0, 1.0));

	float corpo = dentro * mix(0.96, 0.82, raso * (1.0 - branca));
	float molhado = smoothstep(-0.035, 0.0, d) * 0.38 * (1.0 - dentro);
	COLOR = vec4(mix(vec3(0.01, 0.06, 0.07), cor, dentro), corpo + molhado);
}
