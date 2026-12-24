shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix;
uniform vec3 cor : source_color;
void fragment(){
	float d = length(UV - 0.5) * 2.0;
	float e = fwidth(d);
	float anel = smoothstep(0.80 - e, 0.80, d) * (1.0 - smoothstep(0.96, 0.96 + e, d));
	ALBEDO = cor * 0.9;
	ALPHA = anel * 0.75 + (1.0 - smoothstep(0.0, 0.96, d)) * 0.0 + step(d, 0.8) * 0.14;
}
