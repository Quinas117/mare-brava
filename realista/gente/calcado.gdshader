shader_type spatial;
render_mode cull_disabled;
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D rel : hint_normal, filter_linear_mipmap_anisotropic;
uniform float claro = 1.5;
void fragment(){
	vec3 c = texture(cor, UV).rgb * claro;
	ALBEDO = c; NORMAL_MAP = texture(rel, UV).xyz; NORMAL_MAP_DEPTH = 1.1;
	ROUGHNESS = 0.42; SPECULAR = 0.5; CLEARCOAT = 0.25; CLEARCOAT_ROUGHNESS = 0.3;
}
