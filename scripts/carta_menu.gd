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
var trancada := 0          # taças da campanha a que se ganha; 0 se já se tem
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

## Parte do retrato que tem figura. Ler os píxeis demora uns milésimos por carta: preparacao.gd pede-as todas antes do menu.
static func corte(t: Texture2D) -> Rect2:
	if not _cortes.has(t):
		_cortes[t] = Rect2(Vector2.ZERO, t.get_size())
		var imagem := t.get_image()
		if imagem != null and not imagem.is_empty():
			if imagem.is_compressed():
				imagem.decompress()
			var usado := imagem.get_used_rect()
			if usado.has_area():
				_cortes[t] = Rect2(usado)
	return _cortes[t]

## Desenha o retrato sem as margens vazias, para todas as figuras encherem o espaço por igual.
static func retrato(tela: CanvasItem, t: Texture2D, r: Rect2) -> void:
	if t is ViewportTexture:  # ainda a ser fotografado
		tela.draw_texture_rect(t, r, false)
		return
	var c := corte(t)
	var k := minf(r.size.x / c.size.x, r.size.y / c.size.y)
	var tam := c.size * k
	tela.draw_texture_rect_region(t, Rect2(r.get_center() - tam / 2, tam), c)

## Carta em miniatura, sem nome nem custo: o feitiço com a cercadura azul, a tropa com o meio do cenário dela.
static func mini(tela: CanvasItem, id: String, t: Texture2D, r: Rect2) -> void:
	if Cartas.feitico(id):
		tela.draw_style_box(Desenho.placa(Desenho.CARTA, 3, Desenho.COBALTO), r)
		retrato(tela, t, r.grow(-4))
		return
	tela.draw_style_box(Desenho.placa(Desenho.CARTA, 8), r)
	var onde := r.grow(-3)
	var parte := onde.size * minf(t.get_width() / onde.size.x, t.get_height() / onde.size.y)
	tela.draw_texture_rect_region(t, onde, Rect2((t.get_size() - parte) * Vector2(0.5, 0.15), parte))  # mais para cima, para não cortar as cabeças

static func custo(tela: CanvasItem, c: Vector2, valor: int, k := 1.0) -> void:
	tela.draw_circle(c, 18 * k, Desenho.TINTA, true, -1, true)
	tela.draw_circle(c, 15 * k, Desenho.ESPUMA, true, -1, true)
	tela.draw_string(TITULO, c + Vector2(-15, 8) * k, str(valor), HORIZONTAL_ALIGNMENT_CENTER, 30 * k, int(22 * k), Desenho.TINTA)

## Tamanho da letra com que o nome cabe na largura dada.
static func corpo(nome: String, larg: float, maior: int) -> int:
	var tam := maior
	while tam > 12 and LETRA.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > larg:
		tam -= 1
	return tam

## Carta de feitiço: o azulejo e o nome, à largura que houver. base: altura da linha do nome, a contar de baixo.
static func azulejo(tela: CanvasItem, t: Texture2D, r: Rect2, nome: String, margem: float, base: float, acesa := false) -> void:
	tela.draw_style_box(Desenho.placa(Desenho.COBALTO, 4, Color.TRANSPARENT, 12 if acesa else 7), r.grow(-1))
	tela.draw_texture_rect(t, r, false, Color(1.08, 1.08, 1.08) if acesa else Color.WHITE)
	var larg := r.size.x - margem * 2
	tela.draw_string(LETRA, Vector2(r.position.x + margem, r.end.y - base), nome, HORIZONTAL_ALIGNMENT_CENTER, larg, corpo(nome, larg - 6, 18), Desenho.TINTA_AZUL)

func _draw() -> void:
	_carta()
	if trancada > 0:
		draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.62), 4 if Cartas.feitico(id) else 14), Rect2(Vector2.ZERO, TAMANHO))
		Desenho.taca(self, Vector2(TAMANHO.x / 2, 60), Desenho.SOL, 1.7)
		draw_string(TITULO, Vector2(0, 112), str(trancada), HORIZONTAL_ALIGNMENT_CENTER, TAMANHO.x, 28, Desenho.CARTA)

func _carta() -> void:
	var d: Dictionary = Cartas.CARTAS[id]
	var r := Rect2(Vector2.ZERO, TAMANHO)
	var acesa := has_focus() or is_hovered()
	if pegada:
		r.position.y -= 8
	if Cartas.feitico(id):
		if pegada:
			draw_style_box(Desenho.placa(Desenho.SOL, 7), r.grow(4))
		azulejo(self, Realista.azulejo(id), r, d.nome, 13, 17, acesa or pegada)
		custo(self, r.position + Vector2(13, 13), d.custo)
		if has_focus():
			draw_style_box(_anel(), r.grow(5))
		return
	draw_style_box(Desenho.placa(Desenho.CARTA, 14, Desenho.SOL if pegada else Desenho.CARTA, 12 if acesa or pegada else 6), r)
	draw_texture_rect(_retratos[id], Rect2(r.position + Vector2(5, 5), Vector2(116, 108)), false, Color(1.1, 1.1, 1.1) if acesa else Color.WHITE)
	draw_string(LETRA, r.position + Vector2(0, 135), d.nome, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, corpo(d.nome, r.size.x - 16, 19), Desenho.TINTA)
	custo(self, r.position + Vector2(13, 13), d.custo)
	if has_focus():
		draw_style_box(_anel(), r.grow(5))

static func _anel() -> StyleBoxFlat:
	var s := Desenho.placa(Color.TRANSPARENT, 18, Desenho.SOL)
	s.draw_center = false
	return s
