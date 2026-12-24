shader_type spatial;
uniform vec3 iris_a = vec3(0.050, 0.020, 0.008);
uniform vec3 iris_b = vec3(0.30, 0.145, 0.050);
#include "ruido.gdshaderinc"

void fragment(){
	vec2 q = (UV - 0.5) * 10.0;
	float fundo = length(q);
	// a córnea dobra a luz: a íris parece mais funda do que a superfície
	vec3 vt = normalize(vec3(dot(VIEW, TANGENT), dot(VIEW, BINORMAL), dot(VIEW, NORMAL)));
	vec2 d = q + (fundo < 1.0 ? -vt.xy * 0.16 * (1.0 - fundo * fundo) : vec2(0.0));
	float r = length(d), a = atan(d.y, d.x);
	float fib = fbm(vec2(a * 9.0, r * 2.2)) * 0.6 + vn(vec2(a * 34.0, r * 3.5)) * 0.4;
	vec3 iris = mix(iris_a, iris_b, fib * smoothstep(1.02, 0.45, r));
	iris = mix(iris, iris_b * 1.2 * (0.6 + fib), smoothstep(0.55, 0.36, r) * 0.55);
	iris *= mix(1.0, 0.22, smoothstep(0.80, 1.0, r));
	iris *= smoothstep(0.30, 0.36, r);
	vec3 br = vec3(0.70, 0.655, 0.62);
	float veia = smoothstep(0.62, 0.80, fbm(vec2(a * 5.0, r * 1.1) + 3.0)) * smoothstep(1.2, 2.4, r);
	br = mix(br, vec3(0.62, 0.30, 0.25), veia * 0.35 + smoothstep(1.7, 3.2, r) * 0.30);
	vec3 c = mix(iris, br, smoothstep(0.93, 1.07, r));
	// sombra das pálpebras
	c *= COLOR.r;
	ALBEDO = c;
	ROUGHNESS = 0.22;
	SPECULAR = 0.35;
	CLEARCOAT = 1.0;
	CLEARCOAT_ROUGHNESS = 0.02;
}
