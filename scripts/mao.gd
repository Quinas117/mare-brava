extends Node2D
## Barra de cima (tempo, maré, torres) e as cartas em baixo.
## Cada parte é uma Folha, que só se redesenha quando muda.

var p: Partida
var escolhida := -1
var aviso := ""
var aviso_t := 0.0
var retratos := {}
var _estudios := {}
var _em: Folha  # onde se está a desenhar
var _folhas := {}
var titulo: Font = preload("res://fontes/titulo.woff2")
var letra: Font = preload("res://fontes/texto.woff2")

func _ready() -> void:
	_folha("fundo", _fundo)
	_folha("topo", _topo)
	_folha("seguinte", _seguinte.bind(Rect2(206, 616, 76, 92)))
	for i in 4:
		_folha(i, _carta.bind(i))
	_folha("energia", _energia.bind(Rect2(784, 628, 290, 80)))
	_folha("aviso", _mostrar_aviso)
	for id in Cartas.CARTAS:
		retratos[id] = _retrato(id)
	if DisplayServer.get_name() == "headless":
		return
	# depois de fotografadas, ficam só as imagens; as cenas 3D dos retratos já não fazem falta
	await RenderingServer.frame_post_draw
	for id in _estudios:
		var imagem: Image = retratos[id].get_image()
		if imagem != null and not imagem.is_empty():
			retratos[id] = ImageTexture.create_from_image(imagem)
			_estudios[id].queue_free()
	_estudios.clear()

## Fotografa a figura 3D uma vez, para servir de imagem da carta.
func _retrato(id: String) -> Texture2D:
	if Realista.tem(id):
		return Realista.retrato(id)
	var vp := SubViewport.new()
	vp.size = Vector2i(216, 216)
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(vp)
	_estudios[id] = vp
	var amb := WorldEnvironment.new()
	amb.environment = Cenario.ambiente(false)
	amb.environment.ambient_light_energy = 0.62
	vp.add_child(amb)
	var luz := Cenario.sol_estudio()
	luz.light_energy = 0.62
	vp.add_child(luz)
	var n := MeshInstance3D.new()
	n.mesh = Bonecos.malha(id, 0)
	n.rotation_degrees.y = -52
	vp.add_child(n)
	var caixa := n.mesh.get_aabb()
	var cam := Camera3D.new()
	vp.add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = maxf(caixa.size.y, maxf(caixa.size.x, caixa.size.z) * 0.85) * 1.12
	var meio := Vector3(0, caixa.get_center().y, 0)
	cam.look_at_from_position(meio + Vector3(0, 3.5 if Cartas.CARTAS[id].get("tipo", "tropa") == "cura" else 2.0, 7), meio)
	return vp.get_texture()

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
	var m := p.mare()
	var tem: float = p.energia[0]
	_folhas.fundo.mostrar([])
	_folhas.topo.mostrar([ceili(p.tempo_restante()), p.prolongamento, m.baixa, ceili(m.falta), p.pontos(0), p.pontos(1)])
	_folhas.seguinte.mostrar([retratos[p.fila[0][0]]])
	for i in 4:
		if i >= p.mao[0].size():
			_folhas[i].hide()
			continue
		var id: String = p.mao[0][i]
		# o véu desce de meio em meio píxel
		_folhas[i].mostrar([id, retratos[id], i == escolhida, ceili(retangulo(i).size.y * 2 * _falta(id))])
	_folhas.energia.mostrar([floori(tem), floori(tem * 50), p.energia_dupla()])
	if aviso_t > 0:
		_folhas.aviso.mostrar([aviso, _forca_aviso()])
	else:
		_folhas.aviso.hide()

## Parte da energia que ainda falta para jogar a carta.
func _falta(id: String) -> float:
	return 1.0 - minf(1, p.energia[0] / Cartas.CARTAS[id].custo)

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
	var s := ceili(p.tempo_restante())
	var urgente := s <= 10 or p.prolongamento
	var m := p.mare()
	_placa(Rect2(546, 10, 188, 76))
	_texto(titulo, Vector2(546, 46), "%d:%02d" % [s / 60, s % 60], 36, Color("ffb65c") if urgente else Desenho.VIDRADO, 188, HORIZONTAL_ALIGNMENT_CENTER)
	var cor: Color = Desenho.AREIA if m.baixa else Desenho.ESPUMA
	var txt: String = ("Maré sobe em %d s" if m.baixa else "Maré desce em %d s") % ceili(m.falta)
	_texto(letra, Vector2(546, 72), txt, 18, cor, 188, HORIZONTAL_ALIGNMENT_CENTER)
	for lado in 2:
		var r := Rect2(16, 10, 184, 44) if lado == 0 else Rect2(1080, 10, 184, 44)
		_placa(r, 22)
		_em.draw_circle(Vector2(r.position.x + 24 if lado == 0 else r.end.x - 24, 32), 9, Desenho.EQUIPA[lado], true, -1, true)
		_texto(letra, Vector2(r.position.x + 42, 41), ["Tu", "Bot"][lado], 25, Desenho.VIDRADO, 92, HORIZONTAL_ALIGNMENT_LEFT if lado == 0 else HORIZONTAL_ALIGNMENT_RIGHT)
		for i in 3:  # uma coroa por torre derrubada
			var x := r.position.x + 88 + i * 30 if lado == 0 else r.end.x - 102 - i * 30
			_coroa(Vector2(x, 32), Color("f7c04a") if i < p.pontos(lado) else Color(Desenho.VIDRADO, 0.22))

func _coroa(c: Vector2, cor: Color) -> void:
	var pontos := PackedVector2Array()
	for q in [[-10, 8], [-12, -5], [-5, 0], [0, -9], [5, 0], [12, -5], [10, 8]]:
		pontos.append(c + Vector2(q[0], q[1]))
	_em.draw_colored_polygon(pontos, cor)
	pontos.append(pontos[0])
	_em.draw_polyline(pontos, cor, 1.0, true)

func _seguinte(r: Rect2) -> void:
	_texto(letra, r.position - Vector2(0, 9), "A seguir", 17, Desenho.VIDRADO, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	_em.draw_style_box(Desenho.placa(Color("c9d6d4"), 12, Color.TRANSPARENT, 6), r)
	_em.draw_texture_rect(retratos[p.fila[0][0]], Rect2(r.position + Vector2(3, 11), Vector2(70, 70)), false)

func _carta(i: int) -> void:
	var r := retangulo(i)
	if i == escolhida:
		r.position.y -= 14
	var id: String = p.mao[0][i]
	var d: Dictionary = Cartas.CARTAS[id]
	_em.draw_style_box(Desenho.placa(Color("fbf6ea"), 14, Color("ffc857") if i == escolhida else Color("fbf6ea"), 14 if i == escolhida else 8), r)
	_em.draw_style_box(Desenho.placa(Color("cfe3e0"), 10), Rect2(r.position + Vector2(5, 5), Vector2(98, 102)))
	_em.draw_texture_rect(retratos[id], Rect2(r.position + Vector2(5, 6), Vector2(98, 98)), false)
	_texto(letra, r.position + Vector2(0, 129), d.nome, 19 if d.nome.length() < 12 else 16, Desenho.TINTA, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	var falta := _falta(id)
	if falta > 0:
		_em.draw_style_box(Desenho.placa(Color(Desenho.TINTA, 0.5), 14), Rect2(r.position, Vector2(r.size.x, maxf(28, r.size.y * falta))))
	var c := r.position + Vector2(13, 13)
	_em.draw_circle(c, 18, Desenho.TINTA, true, -1, true)
	_em.draw_circle(c, 15, Desenho.ESPUMA, true, -1, true)
	_texto(titulo, c + Vector2(-15, 8), str(d.custo), 22, Desenho.TINTA, 30, HORIZONTAL_ALIGNMENT_CENTER)
	_texto(letra, r.position + Vector2(r.size.x - 19, 24), str(i + 1), 16, Color(Desenho.TINTA, 0.55))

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
		elif k > 0.2:
			_em.draw_style_box(Desenho.placa(Color(Desenho.ESPUMA, 0.5), 5), Rect2(c.position, Vector2(c.size.x * k, c.size.y)))
