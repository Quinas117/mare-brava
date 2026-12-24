shader_type spatial;
// Mar encostado ao cais: fundo claro junto aos muros, rede de luz nos baixios, renda de espuma e vagas largas.
uniform sampler2D onda : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float caixa(vec2 p, vec2 a, vec2 b){ vec2 d = max(a - p, p - b); return length(max(d, 0.0)); }
float rede(vec2 p){ // linhas finas onde dois ruídos se cruzam
	float a = texture(ruido, p + vec2(0.012, 0.006) * TIME).r, b = texture(ruido, p * 1.27 + vec2(0.4) - vec2(0.009, 0.011) * TIME).r;
	return pow(clamp(1.0 - abs(a - b) * 5.0, 0.0, 1.0), 4.0);
}
void fragment(){
	vec3 a = texture(onda, w.xz * 0.15 + vec2(0.01, 0.03) * TIME).xyz * 2.0 - 1.0;
	vec3 b = texture(onda, w.zx * 0.41 + vec2(-0.03, 0.02) * TIME).xyz * 2.0 - 1.0;
	vec3 g = texture(onda, w.xz * 0.032 + vec2(0.004, 0.0) * TIME).xyz * 2.0 - 1.0;
	vec2 n = a.xy * 0.17 + b.xy * 0.10 + g.xy * 0.24;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x, 1.0, n.y)), 0.0)).xyz);
	float d = min(caixa(w.xz, vec2(-0.36, -0.36), vec2(15.36, 14.36)), caixa(w.xz, vec2(16.64, -0.36), vec2(32.36, 14.36)));
	d = min(d, min(caixa(w.xz, vec2(-9.0, -14.0), vec2(14.1, -0.8)), caixa(w.xz, vec2(17.9, -14.0), vec2(41.0, -0.8))));
	d += n.x * 0.5;
	float r = texture(ruido, w.xz * 0.21 + n * 0.10).r;
	float raso = exp(-max(d, 0.0) * 0.75) * (0.75 + 0.5 * r);
	vec3 c = mix(vec3(0.004, 0.040, 0.070), vec3(0.012, 0.135, 0.150), smoothstep(0.0, 0.55, raso));
	c = mix(c, vec3(0.030, 0.205, 0.200), smoothstep(0.45, 1.1, raso));
	c *= 0.85 + 0.5 * smoothstep(0.35, 0.7, texture(ruido, w.xz * 0.018 + vec2(0.002) * TIME).r);
	c += vec3(0.16, 0.30, 0.25) * rede(w.xz * 0.20 + n * 0.15) * smoothstep(0.3, 1.0, raso) * 0.55;
	// espuma: uma orla fina que vai e vem e, mais longe, restos em renda
	float vai = 0.10 + 0.07 * sin(TIME * 0.9 + texture(ruido, w.xz * 0.05).r * 14.0);
	float renda = rede(w.xz * 0.33 + n * 0.2);
	float orla = smoothstep(vai + 0.10, vai - 0.02, d + (r - 0.5) * 0.22);
	float resto = renda * smoothstep(1.15, 0.1, d) * smoothstep(0.35, 0.6, r);
	float espuma = clamp(orla * (0.55 + 0.45 * r) + resto * 0.65, 0.0, 0.92);
	ALBEDO = mix(c, vec3(0.80, 0.85, 0.84), espuma);
	ROUGHNESS = mix(0.09, 0.7, espuma);
	SPECULAR = 0.5;
}
