shader_type spatial;
// Encosta do vulcão: erva em baixo, cinza em cima e brasa na boca.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 w; varying vec3 nw;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment(){
	float a = texture(ruido, w.xz * 0.035).r, b = texture(ruido, w.xz * 0.16).r, c = texture(ruido, w.xz * 0.9).r;
	vec3 erva = mix(vec3(0.075, 0.125, 0.035), vec3(0.19, 0.235, 0.075), smoothstep(0.3, 0.7, a * 0.5 + b * 0.5)) * (0.6 + 0.8 * c);
	float sulco = texture(ruido, vec2(atan(w.z + 50.0, w.x - 34.0) * 2.2, w.y * 0.02)).r;
	vec3 cinza = mix(vec3(0.045, 0.036, 0.036), vec3(0.17, 0.095, 0.070), smoothstep(0.35, 0.65, sulco)) * (0.55 + 0.9 * c) * (0.7 + 0.6 * b);
	float r = smoothstep(4.5, 9.0, w.y + (b - 0.5) * 7.0 + (sulco - 0.5) * 9.0);
	ALBEDO = mix(erva, cinza, r) * COLOR.rgb;
	EMISSION = vec3(1.0, 0.10, 0.01) * smoothstep(17.0, 22.0, w.y + (sulco - 0.5) * 5.0) * smoothstep(0.55, 0.40, b) * 0.9;
	ROUGHNESS = 0.95;
}
