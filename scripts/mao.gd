extends Node2D
## Barra de cima (tempo, maré, torres) e as cartas em baixo.
## Cada parte é uma Folha, que só se redesenha quando muda.

var p: Partida
var escolhida := -1
var aviso := ""
var aviso_t := 0.0
var retratos := {}
var brilha := ""     # carta que a lição quer que se jogue
var _brilho := 0.0
var _em: Folha  # onde se está a desenhar
var _folhas := {}
var titulo: Font = preload("res://fontes/titulo.woff2")
var letra: Font = preload("res://fontes/texto.woff2")

func _ready() -> void:
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_folha("fundo", _fundo)
	_folha("topo", _topo)
	_folha("seguinte", _seguinte.bind(Rect2(206, 616, 76, 92)))
	for i in 4:
		_folha(i, _carta.bind(i))
	_folha("energia", _energia.bind(Rect2(784, 628, 290, 80)))
	_folha("aviso", _mostrar_aviso)
	for id in Cartas.CARTAS:
		retratos[id] = Realista.retrato(id)
		Realista.janela(id, true)  # já prontas quando a partida começa
		if Cartas.feitico(id):
			Realista.azulejo(id, true)

func retangulo(casa: int) -> Rect2:
	return Rect2(300 + casa * 118, 570, 108, 138)

func carta_em(q: Vector2) -> int:
	if p != null:
		for i in p.mao[0].size():
			if retangulo(i).has_point(q):
				return i
	return -1

func avisar(texto: String) -> void:
	aviso = texto
	aviso_t = 2.4

func _folha(nome: Variant, pintar: Callable) -> void:
	var f := Folha.new(func(onde: Folha):
		_em = onde
		pintar.call())
	add_child(f)
	_folhas[nome] = f

func avancar(dt: float) -> void:
	aviso_t = maxf(0, aviso_t - dt)
	if p == null:
		for f: Folha in _folhas.values():
			f.hide()
		return
	_brilho = fmod(_brilho + dt * 4.0, TAU)
	var m := p.mare()
	var tem: float = p.energia[0]
	_folhas.fundo.mostrar([])
	_folhas.topo.mostrar([p.licao, ceili(p.tempo_restante()), p.prolongamento, m.baixa, ceili(m.falta), p.pontos(0), p.pontos(1)])
	_folhas.seguinte.mostrar([retratos[p.fila[0][0]]])
	for i in 4:
		if i >= p.mao[0].size():
			_folhas[i].hide()
			continue
		var id: String = p.mao[0][i]
		# o véu desce de meio em meio píxel
		_folhas[i].mostrar([id, retratos[id], i == escolhida, ceili(retangulo(i).size.y * 2 * _falta(id)), _pulo(i)])
	_folhas.energia.mostrar([floori(tem), floori(tem * 50), p.energia_dupla()])
	if aviso_t > 0:
		_folhas.aviso.mostrar([aviso, _forca_aviso()])
	else:
		_folhas.aviso.hide()

## Quanto a carta está levantada, em píxeis, quando a lição a chama.
func _pulo(i: int) -> int:
	return roundi(6.0 - 6.0 * cos(_brilho)) if p.mao[0][i] == brilha and i != escolhida else 0

## Parte da energia que ainda falta para jogar a carta.
func _falta(id: String) -> float:
	return 1.0 - minf(1, p.energia[0] / Cartas.CARTAS[id].custo)

## Pedaço de uma placa de cantos redondos, a contar do canto de cima à esquerda.
## Uma placa mais pequena não serve: os cantos não cabem nela, e o enchimento parava antes do fim.
static func parte(r: Rect2, raio: float, quanto: Vector2) -> PackedVector2Array:
	var corte := r.size * quanto
	var pontos := PackedVector2Array()
	for canto in 4:
		var centro := Vector2(r.size.x - raio if canto in [1, 2] else raio, r.size.y - raio if canto >= 2 else raio)
		for k in 7:
			pontos.append(centro + Vector2.from_angle(PI + (canto + k / 6.0) * PI / 2) * raio)
	var caixa := PackedVector2Array([Vector2.ZERO, Vector2(corte.x, 0), corte, Vector2(0, corte.y)])
	var dentro := Geometry2D.intersect_polygons(pontos, caixa)
	return Transform2D(0, r.position) * dentro[0] if not dentro.is_empty() else PackedVector2Array()

func _forca_aviso() -> float:
	return snappedf(minf(1, aviso_t * 2), 0.1)

func _texto(f: Font, q: Vector2, s: String, tam: int, cor: Color, larg := -1.0, al := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	_em.draw_string(f, q, s, al, larg, tam, cor)

## A água escurece um pouco para baixo, só para as cartas se destacarem.
func _fundo() -> void:
	var some := Color(Desenho.TINTA, 0.0)
	var fundo := Color(Desenho.TINTA, 0.7)
	_em.draw_polygon([Vector2(0, 590), Vector2(1280, 590), Vector2(1280, 720), Vector2(0, 720)], [some, some, fundo, fundo])

func _mostrar_aviso() -> void:
	var k := _forca_aviso()
	var w := letra.get_string_size(aviso, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 48
	var r := Rect2(640 - w / 2, 100, w, 44)
	_em.draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.86 * k), 22), r)
	_texto(letra, r.position + Vector2(0, 30), aviso, 24, Color(Desenho.VIDRADO, k), w, HORIZONTAL_ALIGNMENT_CENTER)

func _placa(r: Rect2, raio := 16) -> void:
	_em.draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.78), raio, Color.TRANSPARENT, 8), r)

func _topo() -> void:
	if not p.licao:  # na lição está lá o balão
		_relogio()
	for lado in 2:
		var r := Rect2(16, 10, 184, 44) if lado == 0 else Rect2(1080, 10, 184, 44)
		_placa(r, 22)
		_em.draw_circle(Vector2(r.position.x + 24 if lado == 0 else r.end.x - 24, 32), 9, Desenho.EQUIPA[lado], true, -1, true)
		_texto(letra, Vector2(r.position.x + 42, 41), ["Tu", "Mãe" if p.licao else "Bot"][lado], 21 if p.licao and lado == 1 else 25, Desenho.VIDRADO, 92, HORIZONTAL_ALIGNMENT_LEFT if lado == 0 else HORIZONTAL_ALIGNMENT_RIGHT)
		for i in 3:  # uma coroa por torre derrubada
			var x := r.position.x + 88 + i * 30 if lado == 0 else r.end.x - 102 - i * 30
			Desenho.coroa(_em, Vector2(x, 32), Color("f7c04a") if i < p.pontos(lado) else Color(Desenho.VIDRADO, 0.22))

## Baixo e estreito, para não tapar as barras de vida de quem passa na ponte de cima.
func _relogio() -> void:
	var s := ceili(p.tempo_restante())
	var urgente := s <= 10 or p.prolongamento
	var m := p.mare()
	_placa(Rect2(560, 4, 160, 52), 14)
	_texto(titulo, Vector2(560, 32), "%d:%02d" % [s / 60, s % 60], 29, Color("ffb65c") if urgente else Desenho.VIDRADO, 160, HORIZONTAL_ALIGNMENT_CENTER)
	var cor: Color = Desenho.AREIA if m.baixa else Desenho.ESPUMA
	var txt: String = ("Maré sobe em %d s" if m.baixa else "Maré desce em %d s") % ceili(m.falta)
	_texto(letra, Vector2(560, 50), txt, 16, cor, 160, HORIZONTAL_ALIGNMENT_CENTER)

func _seguinte(r: Rect2) -> void:
	_texto(letra, r.position - Vector2(0, 9), "A seguir", 17, Desenho.VIDRADO, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	var id: String = p.fila[0][0]
	if Cartas.feitico(id):
		_em.draw_texture_rect(Realista.azulejo(id, true), r.grow_individual(-2, 0, -2, 0), false)
		return
	_em.draw_style_box(Desenho.placa(Color("c9d6d4"), 12, Color.TRANSPARENT, 6), r)
	_em.draw_texture_rect(retratos[id], Rect2(r.position + Vector2(3, 11), Vector2(70, 70)), false)

func _carta(i: int) -> void:
	var r := retangulo(i)
	var acesa := i == escolhida or _pulo(i) > 0
	r.position.y -= 14 if i == escolhida else _pulo(i)
	var id: String = p.mao[0][i]
	var d: Dictionary = Cartas.CARTAS[id]
	var feitico := Cartas.feitico(id)
	if feitico:
		if acesa:
			_em.draw_style_box(Desenho.placa(Color("ffc857"), 6, Color.TRANSPARENT, 8), r.grow(3))
		CartaMenu.azulejo(_em, Realista.azulejo(id, true), r, d.nome, 10, 15)
	else:
		_moldura(id, d.nome, r, acesa)
	var falta := _falta(id)
	if falta * r.size.y > 0.5:  # um véu com menos de meio píxel não se vê e o motor não o consegue desenhar
		_em.draw_colored_polygon(parte(r, 3 if feitico else 14, Vector2(1, falta)), Color(Desenho.TINTA, 0.5))
	var c := r.position + Vector2(13, 13)
	_em.draw_circle(c, 18, Desenho.TINTA, true, -1, true)
	_em.draw_circle(c, 15, Desenho.ESPUMA, true, -1, true)
	_texto(titulo, c + Vector2(-15, 8), str(d.custo), 22, Desenho.TINTA, 30, HORIZONTAL_ALIGNMENT_CENTER)
	var tecla := r.position + Vector2(r.size.x - 15, 18)
	if feitico:  # em cima da cercadura precisa de fundo
		_em.draw_circle(tecla, 10, Desenho.CARTA, true, -1, true)
	_texto(letra, tecla + Vector2(-10, 6), str(i + 1), 16, Color(Desenho.TINTA, 0.8 if feitico else 0.55), 20, HORIZONTAL_ALIGNMENT_CENTER)

## Carta de tropa: moldura clara, janela com a figura e nome por baixo.
func _moldura(id: String, nome: String, r: Rect2, acesa: bool) -> void:
	_em.draw_style_box(Desenho.placa(Color("fbf6ea"), 14, Color("ffc857") if acesa else Color("fbf6ea"), 14 if acesa else 8), r)
	_em.draw_style_box(Desenho.placa(Color("cfe3e0"), 10), Rect2(r.position + Vector2(5, 5), Vector2(98, 102)))
	var janela := Realista.janela(id, true)
	if janela != null:
		_em.draw_texture_rect(janela, Rect2(r.position + Vector2(5, 5), Vector2(98, 102)), false)
	else:
		_em.draw_texture_rect(retratos[id], Rect2(r.position + Vector2(5, 6), Vector2(98, 98)), false)
	_texto(letra, r.position + Vector2(0, 129), nome, CartaMenu.corpo(nome, r.size.x - 14, 19), Desenho.TINTA, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)

func _energia(r: Rect2) -> void:
	_placa(r)
	var tem: float = p.energia[0]
	_texto(letra, r.position + Vector2(18, 31), "Energia", 21, Desenho.VIDRADO)
	if p.energia_dupla():
		var e := Rect2(r.position + Vector2(98, 12), Vector2(92, 25))
		_em.draw_style_box(Desenho.placa(Color("ffb65c"), 12), e)
		_texto(letra, e.position + Vector2(0, 19), "a dobrar", 17, Desenho.TINTA, e.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	_texto(titulo, r.position + Vector2(r.size.x - 78, 34), str(floori(tem)), 28, Desenho.ESPUMA, 60, HORIZONTAL_ALIGNMENT_RIGHT)
	var w := (r.size.x - 36) / 10
	for i in 10:
		var c := Rect2(r.position + Vector2(18 + i * w + 1.5, 47), Vector2(w - 3, 18))
		_em.draw_style_box(Desenho.placa(Color(1, 1, 1, 0.13), 5), c)
		var k := clampf(tem - i, 0, 1)
		if k >= 1:
			_em.draw_style_box(Desenho.placa(Desenho.ESPUMA, 5), c)
		elif k > 0.01:
			_em.draw_colored_polygon(parte(c, 5, Vector2(k, 1)), Color(Desenho.ESPUMA, 0.5))
