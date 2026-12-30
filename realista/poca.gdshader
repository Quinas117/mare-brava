shader_type spatial;
// Molho da Francesinha a ferver, ou queijo da serra derretido, no chão: beira irregular, bolhas que incham e rebentam e brilho de coisa molhada.
render_mode depth_draw_never, cull_disabled;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform float cheia = 1.0;    // 0 a 1: quanto o molho já se espalhou
uniform float forca = 1.0;    // some-se no fim
uniform float semente = 0.0;
uniform float queijo = 0.0;   // 1: queijo da serra derretido, em vez de molho
vec3 bolhas(vec2 p, float t){ // corpo da bolha, aro e brilho
	vec2 c = floor(p), f = fract(p) - 0.5;
	float s = fract(sin(dot(c, vec2(127.1, 311.7)) + semente) * 43758.5);
	float k = fract(t * (0.6 + 0.8 * s) + s * 9.0);
	vec2 d = f - vec2(fract(s * 17.0) - 0.5, fract(s * 71.0) - 0.5) * 0.45;
	float r = 0.27 * sqrt(k), q = length(d) / max(r, 0.001);
	float vive = step(s, 0.7) * (1.0 - smoothstep(0.88, 1.0, k));
	float brilho = smoothstep(0.32, 0.12, length(d / max(r, 0.001) + vec2(0.35, 0.40)));
	return vec3(1.0 - smoothstep(0.85, 1.0, q), smoothstep(0.65, 0.9, q) * (1.0 - smoothstep(0.92, 1.08, q)), brilho) * vive;
}
float fundo(vec2 u){
	return texture(ruido, u * 0.9 + semente + TIME * 0.02).r * 0.65 + texture(ruido, u * 2.1 - TIME * 0.03).r * 0.35;
}
void fragment(){
	vec2 p = (UV - 0.5) * 2.0;
	float d = length(p), a = atan(p.y, p.x);
	vec2 volta = vec2(cos(a), sin(a)) * 0.16 + semente * 0.37;
	float beira = cheia * (0.86 + 0.34 * (texture(ruido, volta).r - 0.5) + 0.18 * (texture(ruido, volta * 3.0).r - 0.5));
	float dentro = smoothstep(beira, beira - 0.04, d);
	float n = fundo(UV);
	vec3 b = bolhas(p * 4.5 + semente, TIME) + bolhas(p * 8.0 + 3.7, TIME * 1.3) * 0.7;
	vec3 c = mix(vec3(0.26, 0.022, 0.002), vec3(0.62, 0.105, 0.008), smoothstep(0.36, 0.64, n));
	c = mix(c, vec3(0.80, 0.20, 0.02), clamp(b.x * 0.55, 0.0, 1.0));
	c = mix(c, vec3(0.95, 0.42, 0.09), clamp(b.y * 0.7, 0.0, 1.0));
	vec3 amanteigado = mix(vec3(0.62, 0.30, 0.055), vec3(0.86, 0.56, 0.17), smoothstep(0.34, 0.66, n)); // sem ferver
	c = mix(c, amanteigado, queijo);
	b *= 1.0 - queijo;
	float labio = smoothstep(beira - 0.13, beira - 0.02, d); // a beira é mais grossa e escura
	c = mix(c * (1.0 - mix(0.5, 0.18, queijo) * labio), vec3(1.0, 0.86, 0.66), clamp(b.z * 0.7, 0.0, 1.0));
	ALBEDO = c;
	NORMAL_MAP = normalize(vec3(n - fundo(UV + vec2(0.02, 0.0)), n - fundo(UV + vec2(0.0, 0.02)), 0.22)) * 0.5 + 0.5;
	ROUGHNESS = 0.26;
	SPECULAR = 0.4;
	EMISSION = c * 0.22 * (1.0 - queijo);
	ALPHA = dentro * forca * 0.97;
}
