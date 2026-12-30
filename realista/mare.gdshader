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

// ruído de encostas, sem os bicos do de cima: serve para a linha da água, que se vê em movimento
vec2 rumo(vec2 p) {
	float a = 6.2832 * acaso(p);
	return vec2(cos(a), sin(a));
}

float suave(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(dot(rumo(i), f), dot(rumo(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0)), u.x),
		mix(dot(rumo(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0)), dot(rumo(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0)), u.x), u.y);
}

float rebentacao(float y, float t) {
	float larga = sin(y * 3.1 + t * 0.7) * 0.6 + sin(y * 6.7 - t * 0.9) * 0.4;
	float curta = suave(vec2(y * 5.0 + t * 0.11, t * 0.45)) + suave(vec2(y * 12.0 - t * 0.17, t * 0.8 + 40.0)) * 0.35;
	return larga * mix(0.008, 0.026, agitacao) + curta * mix(0.014, 0.060, agitacao);
}

// renda de espuma: a distância ao meio da bolha mais próxima, para os buracos saírem redondos
float malhas(vec2 p, float t) {
	vec2 i = floor(p);
	vec2 f = p - i;
	float perto = 9.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = vec2(float(x), float(y));
			float a = 6.2832 * acaso(i + c) + t;
			perto = min(perto, length(c + 0.5 + 0.36 * vec2(cos(a), sin(a + 1.3)) - f));
		}
	}
	return perto;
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

	// a espuma anda agarrada à beira da água: a onda leva-a consigo, não passa por cima dela
	float larg = mix(0.045, 0.085, agitacao);
	float branca = 0.0;
	float rasto = 0.0;
	if (d > -0.01 && d < larg) {
		float longe = clamp(d / larg, 0.0, 1.0);
		vec2 w = vec2(d * 1.7778, UV.y + fase * 0.006);
		w += vec2(suave(w * 9.0 + 3.0), suave(w * 9.0 + 21.0)) * 0.035;
		float grossa = malhas(w * vec2(26.0, 21.0), fase * 0.35);
		float fina = malhas(w * vec2(58.0, 48.0) + 7.0, fase * 0.5);
		float gasta = longe + 0.55 * suave(vec2(UV.y * 8.0, fase * 0.25)) + 0.35 * suave(w * 17.0);
		float buraco = mix(0.26, 0.98, clamp(gasta, 0.0, 1.0));  // quanto mais longe da beira, maiores os buracos
		float renda = smoothstep(buraco, buraco + 0.20, grossa + 0.10 * fina);
		renda = max(renda, 0.55 * smoothstep(buraco + 0.12, buraco + 0.38, fina));
		float crista = 1.0 - smoothstep(0.003, 0.006 + mix(0.005, 0.011, agitacao) * (0.6 + 0.9 * grossa), d);
		branca = max(crista, renda * smoothstep(0.0, 0.45, 1.0 - longe) * 0.9);
	}
	float faixa = 1.0 - smoothstep(0.0, 0.020, abs(d2));  // o que ficou da onda anterior
	if (faixa > 0.0) {
		rasto = faixa * smoothstep(0.50, 0.85, malhas(vec2(d2 * 1.7778, UV.y) * 24.0 + 3.0, fase * 0.3)) * 0.45;
	}
	cor = mix(cor, vec3(0.93, 0.98, 0.97), clamp(max(branca, rasto), 0.0, 1.0));

	float corpo = dentro * mix(0.96, 0.82, raso * (1.0 - branca));
	float molhado = smoothstep(-0.035, 0.0, d) * 0.38 * (1.0 - dentro);
	COLOR = vec4(mix(vec3(0.01, 0.06, 0.07), cor, dentro), corpo + molhado);
}
