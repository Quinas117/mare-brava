class_name Saltar
extends Button
## Botão discreto no canto de baixo, para sair da apresentação ou da lição.

func _init(texto: String, faz: Callable) -> void:
	text = texto
	focus_mode = FOCUS_NONE
	add_theme_font_override("font", Menus.LETRA)
	add_theme_font_size_override("font_size", 20)
	for cor in ["font_color", "font_hover_color", "font_pressed_color"]:
		add_theme_color_override(cor, Desenho.VIDRADO)
	for x in [["normal", 0.72], ["hover", 0.95], ["pressed", 1.0]]:
		var s: StyleBoxFlat = Desenho.placa(Color(Desenho.TINTA, x[1]), 14).duplicate()
		s.set_content_margin_all(10)
		s.content_margin_left = 18
		s.content_margin_right = 18
		add_theme_stylebox_override(x[0], s)
	set_anchors_and_offsets_preset(PRESET_BOTTOM_RIGHT, PRESET_MODE_MINSIZE, 22)
	grow_horizontal = GROW_DIRECTION_BEGIN
	grow_vertical = GROW_DIRECTION_BEGIN
	pressed.connect(faz)
