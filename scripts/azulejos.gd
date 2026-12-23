extends Node2D
## Pinta o chão de azulejos. É desenhado uma vez e usado como textura no cenário 3D.

const C := 72.0

func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for x in int(Partida.L):
		for y in int(Partida.A):
			var r := Rect2(x * C, y * C, C, C)
			var tinta: Color = Desenho.EQUIPA[0] if x < Partida.L / 2 else Desenho.EQUIPA[1].darkened(0.1)
			draw_rect(r, Desenho.VIDRADO.lerp(tinta, 0.07).darkened(rng.randf() * 0.05))
			_quarto(r, tinta, x % 2, y % 2)
			draw_rect(r, Color(Desenho.FUNDO, 0.22), false, 2)

## Cada azulejo é um quarto de roseta: quatro juntos fazem o desenho completo.
func _quarto(r: Rect2, tinta: Color, dx: int, dy: int) -> void:
	var centro := r.position + Vector2(0 if dx else C, 0 if dy else C)
	var sx := 1.0 if dx else -1.0
	var sy := 1.0 if dy else -1.0
	var cor := Color(tinta, 0.36)
	var petala := PackedVector2Array()
	for i in 13:
		var k := i / 12.0
		var w := sin(k * PI) * 0.17
		petala.append(centro + Vector2(sx, sy) * C * 0.62 * k + Vector2(-sx, sy) * C * w)
	for i in range(11, 0, -1):
		var k := i / 12.0
		petala.append(centro + Vector2(sx, sy) * C * 0.62 * k - Vector2(-sx, sy) * C * sin(k * PI) * 0.17)
	draw_colored_polygon(petala, Color(tinta, 0.26))
	var a := Vector2(sx, 0).angle()
	var b := a + PI / 2 * sx * sy
	draw_arc(centro, C * 0.8, a, b, 20, cor, 4, true)
	draw_arc(centro, C * 0.16, a, b, 10, cor, 5, true)
	var fora := centro + Vector2(sx, sy) * C
	draw_arc(fora, C * 0.2, a + PI, b + PI, 10, cor, 5, true)
