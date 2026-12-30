extends Node2D
## Balão da lição: D. Afonso Henriques, o que ele diz e em que passo se vai. Fica no lugar do relógio.

const R := Rect2(208, 4, 864, 78)  # acaba antes das barras de vida das guaritas de cima
var _folha: Folha
var _nome := ""
var _passo := 0
var _cara: Texture2D

func _ready() -> void:
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_folha = Folha.new(_pintar)
	add_child(_folha)
	hide()

func mostrar(nome: String, passo: int) -> void:
	if _cara == null:
		_cara = load("res://realista/cara_afonso.png")
	_nome = nome
	_passo = passo
	_folha.mostrar([nome, passo])
	show()

## Entra de um salto a cada fala nova.
func saltar() -> void:
	position.y = -14
	modulate.a = 0.4
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "position:y", 0.0, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 1.0, 0.15)

func _pintar(onde: Folha) -> void:
	onde.draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.92), 18, Color.TRANSPARENT, 10), R)
	onde.draw_texture_rect(_cara, Rect2(R.position + Vector2(6, -2), Vector2(80, 80)), false)
	onde.draw_string(Menus.TITULO, R.position + Vector2(98, 22), Guiao.NOMES.afonso, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Desenho.SOL)
	onde.draw_multiline_string(Menus.LETRA, R.position + Vector2(98, 45), Guiao.FALAS[_nome], HORIZONTAL_ALIGNMENT_LEFT, 752, 21, 2, Desenho.VIDRADO)
	for i in Licao.PASSOS:
		var c := Vector2(R.end.x - 22 - (Licao.PASSOS - 1 - i) * 18, R.position.y + 17)
		onde.draw_circle(c, 5.5, Desenho.ESPUMA if i < _passo else Color(Desenho.VIDRADO, 0.22), true, -1, true)
