shader_type spatial;
// O rio de lava do Vulcão, no lugar da água: crosta escura com fendas a arder, mais abertas no canal.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = w.xz;
	vec2 n = vec2(texture(ruido, p * 0.06).r, texture(ruido, p.yx * 0.06 + 0.4).r) - 0.5;
	p += n * 1.6;
	float a = texture(ruido, p * 0.10 + TIME * 0.002).r, b = texture(ruido, p.yx * 0.13 + 0.37).r;
	float f = clamp(1.0 - abs(a - b) * 6.0, 0.0, 1.0);
	float canal = smoothstep(1.3, 0.2, abs(w.x - 16.0));
	float q = pow(f, mix(5.0, 1.6, canal)) * mix(0.75, 1.0, canal) + canal * 0.10;
	float gr = texture(ruido, w.xz * 0.9).r;
	vec3 crosta = vec3(0.045, 0.040, 0.042) * (0.5 + 1.2 * gr);
	vec3 quente = mix(vec3(0.55, 0.03, 0.0), vec3(1.0, 0.30, 0.02), smoothstep(0.25, 0.75, q));
	quente = mix(quente, vec3(1.0, 0.72, 0.22), smoothstep(0.78, 1.0, q));
	ALBEDO = crosta;
	EMISSION = quente * smoothstep(0.10, 0.62, q) * 2.1;
	ROUGHNESS = 0.8;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3((a - 0.5) * 1.6, 1.0, (gr - 0.5) * 1.2)), 0.0)).xyz);
}
