class_name CartaMenu
extends Button
## Uma carta nos menus, igual às da partida.

const TITULO := preload("res://fontes/titulo.woff2")
const LETRA := preload("res://fontes/texto.woff2")
const TAMANHO := Vector2(126, 146)

var id := ""
var pegada := false:       # à espera de trocar com outra
	set(sim):
		pegada = sim
		queue_redraw()
var _retratos := {}
static var _cortes := {}   # parte de cada retrato que tem figura

func _init(qual: String, retratos: Dictionary) -> void:
	id = qual
	_retratos = retratos
	size = TAMANHO
	pivot_offset = TAMANHO / 2
	flat = true
	tooltip_text = ""
	accessibility_name = Cartas.CARTAS[id].nome
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for estado in ["normal", "hover", "pressed", "focus"]:
		add_theme_stylebox_override(estado, StyleBoxEmpty.new())
	for sinal: Signal in [mouse_entered, mouse_exited, focus_entered, focus_exited]:
		sinal.connect(queue_redraw)

## Desenha o retrato sem as margens vazias, para todas as figuras encherem o espaço por igual.
static func retrato(tela: CanvasItem, t: Texture2D, r: Rect2) -> void:
	if not _cortes.has(t):
		var corte := Rect2(Vector2.ZERO, t.get_size())
		if t is not ViewportTexture:
			var imagem := t.get_image()
			if imagem != null and not imagem.is_empty():
				if imagem.is_compressed():
					imagem.decompress()
				var usado := imagem.get_used_rect()
				if usado.has_area():
					corte = Rect2(usado)
			_cortes[t] = corte
		else:  # ainda a ser fotografado
			tela.draw_texture_rect(t, r, false)
			return
	var c: Rect2 = _cortes[t]
	var k := minf(r.size.x / c.size.x, r.size.y / c.size.y)
	var tam := c.size * k
	tela.draw_texture_rect_region(t, Rect2(r.get_center() - tam / 2, tam), c)

static func custo(tela: CanvasItem, c: Vector2, valor: int, k := 1.0) -> void:
	tela.draw_circle(c, 18 * k, Desenho.TINTA, true, -1, true)
	tela.draw_circle(c, 15 * k, Desenho.ESPUMA, true, -1, true)
	tela.draw_string(TITULO, c + Vector2(-15, 8) * k, str(valor), HORIZONTAL_ALIGNMENT_CENTER, 30 * k, int(22 * k), Desenho.TINTA)

func _draw() -> void:
	var d: Dictionary = Cartas.CARTAS[id]
	var r := Rect2(Vector2.ZERO, TAMANHO)
	var acesa := has_focus() or is_hovered()
	if pegada:
		r.position.y -= 8
	draw_style_box(Desenho.placa(Desenho.CARTA, 14, Desenho.SOL if pegada else Desenho.CARTA, 12 if acesa or pegada else 6), r)
	draw_style_box(Desenho.placa(Color("e4f3ee") if acesa else Desenho.JANELA, 10), Rect2(r.position + Vector2(5, 5), Vector2(116, 108)))
	retrato(self, _retratos[id], Rect2(r.position + Vector2(12, 10), Vector2(102, 98)))
	draw_string(LETRA, r.position + Vector2(0, 135), d.nome, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 19, Desenho.TINTA)
	custo(self, r.position + Vector2(13, 13), d.custo)
	if has_focus():
		draw_style_box(_anel(), r.grow(5))

static func _anel() -> StyleBoxFlat:
	var s := Desenho.placa(Color.TRANSPARENT, 18, Desenho.SOL)
	s.draw_center = false
	return s
