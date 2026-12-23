shader_type spatial;
render_mode cull_disabled;
uniform sampler2D cor_t : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 cor : source_color = vec3(1.0);
uniform sampler2D fio_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fio_c : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float escala = 12.0;
uniform float forca = 1.0;
uniform bool tingir = false;
uniform vec3 equipa : source_color = vec3(0.0, 0.0, 1.0);
void fragment(){
	vec3 f = texture(fio_c, UV * escala).rgb;
	vec3 c = texture(cor_t, UV).rgb * cor;
	if (tingir) { // só as zonas de cor viva passam à cor da equipa; o branco fica
		float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b));
		c = mix(c, equipa * clamp(mx / 0.32, 0.45, 1.25), smoothstep(0.55, 0.8, (mx - mn) / (mx + 0.0001)));
	}
	ALBEDO = c * mix(1.0, clamp(dot(f, vec3(0.333)) / 0.55, 0.5, 1.35), 0.45);
	NORMAL_MAP = texture(fio_n, UV * escala).xyz;
	NORMAL_MAP_DEPTH = forca;
	ROUGHNESS = 0.88;
	SPECULAR = 0.3;
	RIM = 0.25; RIM_TINT = 0.6;
}
