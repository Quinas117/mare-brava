shader_type spatial;
// Olho para as partidas: as mesmas cores, sem o desenho da íris nem as veias.
uniform vec3 iris_a = vec3(0.050, 0.020, 0.008);
uniform vec3 iris_b = vec3(0.30, 0.145, 0.050);
void fragment(){
	float r = length((UV - 0.5) * 10.0);
	vec3 iris = mix(iris_a, iris_b, 0.5 * smoothstep(1.02, 0.45, r)) * mix(1.0, 0.22, smoothstep(0.80, 1.0, r)) * smoothstep(0.30, 0.36, r);
	vec3 br = mix(vec3(0.70, 0.655, 0.62), vec3(0.62, 0.30, 0.25), smoothstep(1.7, 3.2, r) * 0.30);
	ALBEDO = mix(iris, br, smoothstep(0.93, 1.07, r)) * COLOR.r;
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
}
