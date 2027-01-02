shader_type spatial;
// Papelinhos da festa da vitória (festa.gd): o caminho de cada um é calculado aqui, a partir de
// "tempo", por isso os 900 custam ao processador o mesmo que um só.
render_mode cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
uniform float tempo = 0.0;
uniform vec3 canhoes[4];           // de onde saem disparados
uniform vec3 cores[6] : source_color;
varying flat vec3 cor;
float acaso(float n){ return fract(sin(n * 12.9898) * 43758.5453); }
void vertex(){
	float i = float(INSTANCE_ID) + 1.0;
	float a = acaso(i), b = acaso(i + 711.0), c = acaso(i + 1423.0), d = acaso(i + 2139.0);
	bool chuva = INSTANCE_ID % 5 < 2;
	float t = tempo - (chuva ? a * 2.6 : floor(a * 3.0) * 0.55 + b * 0.12);
	vec3 de, v;
	if (chuva) {                   // cai do céu sobre o campo todo
		de = vec3(-1.0 + 34.0 * b, 15.0 + 4.0 * d, -1.0 + 17.0 * c);
		v = vec3((d - 0.5) * 3.0, 0.0, (a - 0.5) * 3.0);
	} else {                       // sobe dos quatro canhões, abranda no ar e vem a planar
		de = canhoes[INSTANCE_ID % 4];
		float r = TAU * c, f = sqrt(d) * 13.0;
		v = vec3(cos(r) * f, 20.0 + 14.0 * b, sin(r) * f);
	}
	float k = (1.0 - exp(-2.2 * max(t, 0.0))) / 2.2;
	vec3 p = de + v * k;
	p.y -= (2.6 + 1.6 * c) * (max(t, 0.0) - k);
	bool rio = p.x > 14.6 && p.x < 17.4;
	float chao = rio ? -2.0 : 0.06 + 0.03 * d;
	float ar = smoothstep(0.0, 0.9, p.y - chao);   // 0 quando pousa: deixa de abanar e fica deitado
	p.x += sin(t * (2.0 + b * 2.0) + a * TAU) * 0.55 * ar;
	p.z += cos(t * (1.7 + c * 2.0) + b * TAU) * 0.45 * ar;
	p.y = max(p.y, chao);
	float g = a * TAU;
	float x = (t * (4.0 + 5.0 * b) + c * TAU) * ar, z = (t * (2.0 + 4.0 * d)) * ar * 0.6;
	mat3 ry = mat3(vec3(cos(g), 0, -sin(g)), vec3(0, 1, 0), vec3(sin(g), 0, cos(g)));
	mat3 rx = mat3(vec3(1, 0, 0), vec3(0, cos(x), sin(x)), vec3(0, -sin(x), cos(x)));
	mat3 rz = mat3(vec3(cos(z), sin(z), 0), vec3(-sin(z), cos(z), 0), vec3(0, 0, 1));
	mat3 m = ry * rz * rx;
	float vivo = step(0.0, t) * (1.0 - smoothstep(9.0, 11.0, t - a));
	VERTEX = p + m * (VERTEX * vec3(0.75 + 0.5 * b, 1.0, 0.75 + 0.5 * c)) * vivo;
	NORMAL = m * vec3(0, 1, 0);
	cor = cores[int(d * 5.99)];
}
void fragment(){
	ALBEDO = cor;
	ROUGHNESS = 0.9;
	BACKLIGHT = cor * 0.5;         // o papel deixa passar a luz: nenhum fica preto do avesso
}
