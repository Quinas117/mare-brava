shader_type spatial;
uniform sampler2D onda : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float caixa(vec2 p, vec2 a, vec2 b){ vec2 d = max(a - p, p - b); return length(max(d, 0.0)); }
void fragment(){
	vec3 a = texture(onda, w.xz * 0.16 + vec2(0.01, 0.035) * TIME).xyz * 2.0 - 1.0;
	vec3 b = texture(onda, w.zx * 0.37 + vec2(-0.03, 0.02) * TIME).xyz * 2.0 - 1.0;
	vec3 g = texture(onda, w.xz * 0.035 + vec2(0.004, 0.0) * TIME).xyz * 2.0 - 1.0;
	vec2 n = a.xy * 0.20 + b.xy * 0.13 + g.xy * 0.22;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x, 1.0, n.y)), 0.0)).xyz);
	float d = min(caixa(w.xz, vec2(-0.36, -0.36), vec2(15.36, 14.36)), caixa(w.xz, vec2(16.64, -0.36), vec2(32.36, 14.36)));
	d = min(d, min(caixa(w.xz, vec2(-9.0, -14.0), vec2(14.1, -0.8)), caixa(w.xz, vec2(17.9, -14.0), vec2(41.0, -0.8))));
	float r = texture(ruido, w.xz * 0.5 + n * 0.3 + vec2(0.0, 0.03) * TIME).r;
	r = mix(r, texture(ruido, w.xz * 1.3 - n * 0.2).r, 0.3);
	float espuma = smoothstep(0.42, 1.0, r + smoothstep(0.6, 0.0, d) * 0.45) * smoothstep(0.75, 0.0, d);  // sem recortes duros, que ao longe parecem píxeis
	float raso = exp(-d * 1.4);
	vec3 c = mix(vec3(0.006, 0.045, 0.075), vec3(0.025, 0.14, 0.14), raso);
	ALBEDO = mix(c, vec3(0.75, 0.8, 0.8), espuma);
	ROUGHNESS = mix(0.06, 0.7, espuma);
	SPECULAR = 0.5;
}
