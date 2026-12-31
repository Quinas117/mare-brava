shader_type spatial;
// Cabelo, pelo e lã: cada fio é uma fita virada para a câmara. Ver fita() em ferramentas/gente/gente.py.
render_mode cull_disabled, specular_disabled, ambient_light_disabled;
uniform bool tingir = false;
uniform vec3 equipa : source_color = vec3(0.0);
uniform float alarga = 1.0; // quanto engrossa cada fio visto de longe
varying float brilho;
varying vec3 tg; varying vec3 cf; varying float tt;
void vertex(){ // UV2: x largura em milímetros, y brilho (mais 2 nos fios com a cor da equipa)
	vec3 T = normalize(NORMAL);
	vec3 olho = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vec3 V = normalize(olho - VERTEX);
	vec3 S = normalize(cross(T, V));
	float longe = smoothstep(7.0, 12.0, length(olho - VERTEX)); // ao longe há menos fios: ver ferramentas/gente/aliviar_perto.gd
	tt = 1.0 - UV.y; // o Blender guarda o V ao contrário
	float b = 1.0 - UV2.y;
	VERTEX += S * (UV.x * 2.0 - 1.0) * UV2.x * 0.001 * mix(1.0, alarga, longe) * mix(1.0, 0.25, tt * tt);
	tg = (VIEW_MATRIX * MODEL_MATRIX * vec4(T, 0.0)).xyz;
	NORMAL = V;
	cf = COLOR.rgb * 0.25;
	if (tingir) cf = mix(cf, equipa * max(cf.r, max(cf.g, cf.b)) * 1.6, step(1.5, b));
	brilho = b > 1.5 ? b - 2.0 : b;
}
void fragment(){
	ALBEDO = cf * mix(0.35, 1.15, smoothstep(0.0, 0.7, tt));
	ROUGHNESS = 0.5;
	vec3 T = normalize(tg);
	vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	float s = sqrt(max(0.0, 1.0 - pow(dot(T, up), 2.0)));
	EMISSION = ALBEDO * (vec3(0.42, 0.50, 0.62) * (0.5 + 0.5 * s)) * mix(0.2, 0.8, tt) * 0.7 + vec3(0.010, 0.012, 0.016) * s * tt;
	NORMAL = normalize(VIEW - T * dot(VIEW, T));
}
void light(){
	vec3 T = normalize(tg);
	float tl = dot(T, LIGHT), tv = dot(T, VIEW);
	float sl = sqrt(max(0.0, 1.0 - tl * tl)), sv = sqrt(max(0.0, 1.0 - tv * tv));
	float ct = sl * sv - tl * tv;
	float dif = sl * (0.35 + 0.65 * clamp(dot(NORMAL, LIGHT) * 0.5 + 0.5, 0.0, 1.0));
	float r1 = pow(max(0.0, cos(acos(clamp(ct, -1.0, 1.0)) - 0.10)), 90.0);
	float r2 = pow(max(0.0, cos(acos(clamp(ct, -1.0, 1.0)) + 0.14)), 22.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * dif * 0.55;
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * (r1 * 0.015 + r2 * 0.8 * ALBEDO) * smoothstep(0.1, 0.5, tt) * brilho;
}
