shader_type spatial;
// Pó, fumo, espuma e rasto: folhas viradas para a câmara, todas desenhadas de uma vez (enxame.gd).
// COLOR.a abaixo de 1 é pó ou fumo, de bordas esbatidas; a 1 é uma gota ou faísca, de borda nítida.
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
varying float acaso;
void vertex(){
	float r = length(MODEL_MATRIX[0].xyz);
	vec3 c = MODEL_MATRIX[3].xyz;
	vec2 g = normalize(MODEL_MATRIX[0].xy); // cada folha vem rodada ao acaso
	acaso = g.x;
	c.y = max(c.y, r * 0.55); // não corta o chão
	vec3 v = (VIEW_MATRIX * vec4(c, 1.0)).xyz;
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(v + vec3(mat2(g, vec2(-g.y, g.x)) * VERTEX.xy * r, 0.0), 1.0)).xyz;
}
void fragment(){
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float n = texture(ruido, UV * 0.35 + vec2(acaso * 5.0, acaso * 3.0)).r;
	float macio = smoothstep(1.0, 0.3, d + (0.5 - n) * 0.6) * smoothstep(1.0, 0.75, d);
	float nitido = smoothstep(1.0, 0.8, d);
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * mix(0.88 + 0.24 * n, 1.0, step(0.99, COLOR.a));
	ALPHA = COLOR.a * mix(macio, nitido, step(0.99, COLOR.a));
}
