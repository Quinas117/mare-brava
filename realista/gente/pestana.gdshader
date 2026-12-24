shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
void fragment(){ ALBEDO = vec3(0.012, 0.008, 0.006); ALPHA = clamp(texture(cor, UV).a * 1.5, 0.0, 1.0); ROUGHNESS = 0.7; SPECULAR = 0.2; }
