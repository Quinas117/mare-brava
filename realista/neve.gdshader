shader_type spatial;
// Flocos a cair, todos numa só peça. INSTANCE_CUSTOM: velocidade da queda, fase do balanço e tamanho.
render_mode unshaded, shadows_disabled, cull_disabled;
uniform float altura = 14.0;
uniform vec3 cor : source_color = vec3(0.95, 0.97, 1.0);
void vertex(){
	vec4 v = INSTANCE_CUSTOM;
	vec3 c = MODEL_MATRIX[3].xyz;
	c.y = mod(c.y - TIME * v.x, altura) - 0.4;
	c.x += sin(TIME * 0.7 + v.y) * 0.5;
	c.z += cos(TIME * 0.5 + v.y * 1.7) * 0.3;
	vec3 o = (VIEW_MATRIX * vec4(c, 1.0)).xyz + vec3((UV - 0.5) * v.z, 0.0);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(o, 1.0)).xyz;
}
void fragment(){
	if (length(UV - 0.5) > 0.5) discard;
	ALBEDO = cor;
}
