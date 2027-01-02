shader_type spatial;
render_mode unshaded, blend_mul, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Sombras de nuvens sobre tudo o que está em baixo. É um plano à altura do chão que multiplica a imagem:
// como as manchas são largas e macias, não é preciso saber a altura de cada coisa.
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform float forca = 1.0;
uniform vec3 claro = vec3(1.07, 1.05, 1.01);   // ao sol; ao fim da tarde mudam as duas (scripts/tarde.gd)
uniform vec3 escuro = vec3(0.66, 0.73, 0.84);  // à sombra
varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = w.xz * 0.0125 + vec2(0.0070, 0.0028) * TIME;
	float n = texture(ruido, p).r * 0.75 + texture(ruido, p * 2.3 - vec2(0.004, 0.0) * TIME).r * 0.25;
	float s = smoothstep(0.55, 0.72, n) * forca;
	ALBEDO = mix(claro, escuro, s);
}
