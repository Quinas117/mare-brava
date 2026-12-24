// Pele: poros, zona do cabelo e da barba, e luz que entra na pele (o vermelho passa mais longe do que o azul).
// A ideia de alisar a luz por canal vem dos Human Shaders de MatMADNESS (MIT).
// COLOR: r cabelo por baixo dos fios, g cara, b testa e nariz, a sombra própria.
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D rel : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D poros : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D barba : filter_linear_mipmap;
uniform float barba_forca = 0.42;
uniform vec3 cor_cabelo : source_color = vec3(0.10, 0.075, 0.06);
uniform vec3 tinta : source_color = vec3(1.0);
#ifdef PERTO
uniform float sss = 0.25;
#endif
#include "ruido.gdshaderinc"

void fragment(){
	vec3 c = texture(cor, UV).rgb * tinta;
	float b = texture(barba, UV).r * COLOR.g;
	float e = smoothstep(0.15, 0.85, COLOR.r);
#ifdef PERTO
	float m = fbm(UV * 60.0);
#else
	float m = 0.47; // valor médio: da câmara do jogo o desenho dos poros não se vê
#endif
	c *= mix(vec3(1.05, 0.98, 0.95), vec3(0.97, 1.0, 1.02), m);
	c = mix(c, c * vec3(0.62, 0.60, 0.62), b * barba_forca);
	c = mix(c, cor_cabelo * (0.35 + 0.4 * m), e * 0.93);
	ALBEDO = c * mix(vec3(0.42, 0.24, 0.20), vec3(1.0), COLOR.a);
	vec2 n = texture(rel, UV).xy * 2.0 - 1.0;
#ifdef PERTO
	vec2 p = texture(poros, UV * 26.0).xy * 2.0 - 1.0;
#else
	vec2 p = vec2(0.0);
#endif
	NORMAL_MAP = normalize(vec3(n * 0.9 + p * 0.75, 1.0)) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = clamp(0.50 - 0.09 * COLOR.b + (m - 0.5) * 0.16 + dot(p, p) * 0.4 + e * 0.3, 0.3, 0.9);
	SPECULAR = 0.42;
	AO = COLOR.a;
#ifdef PERTO
	SSS_STRENGTH = sss;
#endif
}
void light(){
	float nl = dot(NORMAL, LIGHT);
	vec3 aberto = vec3(0.26, 0.10, 0.07);
	vec3 d = clamp((nl + aberto) / ((1.0 + aberto) * (1.0 + aberto)), 0.0, 1.0);
	DIFFUSE_LIGHT += d * LIGHT_COLOR * ATTENUATION / PI;
	vec3 h = normalize(VIEW + LIGHT);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0), nv = max(dot(NORMAL, VIEW), 0.05), l = max(nl, 0.0), s = 0.0;
	for (int i = 0; i < 2; i++) { // dois brilhos: a pele e a gordura por cima
		float a = ROUGHNESS * ROUGHNESS * (i == 0 ? 1.0 : 0.45), a2 = a * a, q = nh * nh * (a2 - 1.0) + 1.0;
		s += (i == 0 ? 0.7 : 0.3) * a2 / (PI * q * q) * 0.5 / mix(2.0 * l * nv, l + nv, a);
	}
	float f = 0.028 + 0.972 * pow(1.0 - max(dot(LIGHT, h), 0.0), 5.0);
	SPECULAR_LIGHT += s * f * l * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
}
