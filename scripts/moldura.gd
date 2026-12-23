class_name Moldura
extends PanelContainer
## Painel com cercadura de azulejos, usado em todos os menus.

const LADO := 26.0

func _init() -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Desenho.VIDRADO
	s.set_content_margin_all(LADO + 22)
	s.shadow_color = Color(Desenho.FUNDO, 0.45)
	s.shadow_size = 14
	s.shadow_offset = Vector2(0, 6)
	add_theme_stylebox_override("panel", s)
	resized.connect(queue_redraw)

func _draw() -> void:
	var nx := maxi(2, roundi(size.x / LADO))
	var ny := maxi(2, roundi(size.y / LADO))
	var c := Vector2(size.x / nx, size.y / ny)
	for x in nx:
		for y in ny:
			if x == 0 or y == 0 or x == nx - 1 or y == ny - 1:
				_azulejo(Rect2(Vector2(x, y) * c, c), (x + y) % 2 == 0)
	draw_rect(Rect2(Vector2.ZERO, size), Desenho.FUNDO, false, 3)
	draw_rect(Rect2(c, size - c * 2), Desenho.OCRE, false, 4)

func _azulejo(r: Rect2, par: bool) -> void:
	var m := r.get_center()
	var w := r.size.x / 2
	draw_rect(r, Desenho.COBALTO if par else Desenho.VIDRADO)
	var cor := Desenho.VIDRADO if par else Desenho.EQUIPA[0]
	for i in 4:
		var d := Vector2.from_angle(TAU * i / 4 + PI / 4)
		var o := d.orthogonal() * w * 0.32
		draw_colored_polygon(PackedVector2Array([m, m + d * w * 0.55 + o, m + d * w * 1.1, m + d * w * 0.55 - o]), cor)
	draw_circle(m, w * 0.22, Desenho.OCRE)
	draw_rect(r, Color(Desenho.FUNDO, 0.5), false, 1)
