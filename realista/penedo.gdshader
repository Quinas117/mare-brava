shader_type spatial;
// Rochedo: pedra com veios e, nas faces viradas para cima, neve ou erva.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 pedra; uniform vec3 veio; uniform vec3 topo; uniform float quanto = 1.0; uniform float corte = 0.52;
varying vec3 w; varying vec3 nw;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
float tri(float e){ vec3 b = pow(abs(nw), vec3(4.0)); b /= b.x + b.y + b.z; return texture(ruido, w.zy * e).r * b.x + texture(ruido, w.xz * e).r * b.y + texture(ruido, w.xy * e).r * b.z; }
void fragment(){
	float a = tri(0.12), b = tri(0.55), c = tri(1.9);
	vec3 cor = mix(pedra, veio, smoothstep(0.45, 0.62, a)) * (0.45 + 1.1 * b) * (0.65 + 0.7 * c);
	cor *= 1.0 - 0.55 * smoothstep(0.035, 0.0, abs(b - 0.5));
	float t = smoothstep(corte, corte + 0.14, nw.y + (b - 0.5) * 0.55) * quanto;
	ALBEDO = mix(cor, topo * (0.9 + 0.2 * b), t) * COLOR.rgb;
	ROUGHNESS = 0.85;
	float dx = dFdx(b + c * 0.6), dy = dFdy(b + c * 0.6);
	NORMAL = normalize(NORMAL + vec3(-dx, dy, 0.0) * 1.4 * (1.0 - t));
}
