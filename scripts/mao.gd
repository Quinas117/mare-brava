extends Node2D
## Barra de cima (tempo, maré, torres) e as cartas em baixo.

var p: Partida
var escolhida := -1
var aviso := ""
var aviso_t := 0.0
var retratos := {}
var _estudios := {}
var titulo: Font = preload("res://fontes/titulo.woff2")
var letra: Font = preload("res://fontes/texto.woff2")

func _ready() -> void:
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
	return Rect2(200 + casa * 118, 572, 108, 138)

func carta_em(q: Vector2) -> int:
	if p != null:
		for i in p.mao[0].size():
			if retangulo(i).has_point(q):
				return i
	return -1

func avisar(texto: String) -> void:
	aviso = texto
	aviso_t = 2.4

func avancar(dt: float) -> void:
	aviso_t = maxf(0, aviso_t - dt)
	queue_redraw()

func _texto(f: Font, q: Vector2, s: String, tam: int, cor: Color, larg := -1.0, al := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(f, q, s, al, larg, tam, cor)

func _draw() -> void:
	if p == null:
		return
	draw_rect(Rect2(0, 0, 1280, 46), Color(Desenho.FUNDO, 0.92))
	draw_rect(Rect2(0, 46, 1280, 3), Desenho.OCRE)
	draw_rect(Rect2(0, 600, 1280, 120), Desenho.FUNDO)
	draw_rect(Rect2(0, 597, 1280, 3), Desenho.OCRE)
	_topo()
	for i in p.mao[0].size():
		_carta(i)
	var n: int = p.mao[0].size()
	var seg := Rect2(200 + n * 118 + 6, 626, 70, 86)
	_texto(letra, seg.position - Vector2(0, 10), "A seguir", 17, Desenho.VIDRADO, 70, HORIZONTAL_ALIGNMENT_CENTER)
	draw_rect(seg, Desenho.VIDRADO.darkened(0.15))
	draw_texture_rect(retratos[p.fila[0][0]], Rect2(seg.position + Vector2(0, 12), Vector2(70, 70)), false)
	_energia(Rect2(200 + n * 118 + 104, 652, 400, 34))
	if aviso_t > 0:
		var k := minf(1, aviso_t * 2)
		var r := Rect2(440, 70, 400, 44)
		draw_rect(r, Color(Desenho.FUNDO, 0.88 * k))
		_texto(letra, r.position + Vector2(0, 30), aviso, 24, Color(Desenho.VIDRADO, k), 400, HORIZONTAL_ALIGNMENT_CENTER)

func _topo() -> void:
	var s := ceili(p.tempo_restante())
	var urgente := s <= 10 or p.prolongamento
	_texto(titulo, Vector2(540, 36), "%d:%02d" % [s / 60, s % 60], 32, Desenho.OCRE if urgente else Desenho.VIDRADO, 200, HORIZONTAL_ALIGNMENT_CENTER)
	_texto(letra, Vector2(64, 32), "Tu", 24, Desenho.VIDRADO)
	_texto(letra, Vector2(1016, 32), "Computador", 24, Desenho.VIDRADO, 200, HORIZONTAL_ALIGNMENT_RIGHT)
	for lado in 2:
		for i in 3:
			var q := Vector2(112 + i * 26, 24) if lado == 0 else Vector2(1074 - i * 26, 24)
			var tem := i < p.pontos(lado)
			draw_rect(Rect2(q - Vector2(8, 8), Vector2(16, 16)), Desenho.EQUIPA[lado] if tem else Color(Desenho.VIDRADO, 0.2))
	var m := p.mare()
	var txt: String = ("Maré baixa, sobe em %d s" if m.baixa else "Maré alta, desce em %d s") % ceili(m.falta)
	_texto(letra, Vector2(740, 32), txt, 19, Desenho.AREIA if m.baixa else Color("9fc0ea"))
	if p.energia_dupla():
		_texto(letra, Vector2(330, 32), "Energia a dobrar", 19, Desenho.OCRE)

func _carta(i: int) -> void:
	var r := retangulo(i)
	if i == escolhida:
		r.position.y -= 10
	var id: String = p.mao[0][i]
	var d: Dictionary = Cartas.CARTAS[id]
	draw_rect(r.grow(4), Desenho.OCRE if i == escolhida else Desenho.COBALTO)
	draw_rect(r, Desenho.VIDRADO)
	for q in [[r.position, 0.0], [r.position + Vector2(r.size.x, 0), PI / 2]]:
		draw_arc(q[0], 34, q[1], q[1] + PI / 2, 12, Color(Desenho.COBALTO, 0.3), 4, true)
	draw_texture_rect(retratos[id], Rect2(r.position + Vector2(3, 5), Vector2(102, 102)), false)
	draw_rect(Rect2(r.position + Vector2(0, 112), Vector2(r.size.x, 26)), Desenho.COBALTO)
	draw_rect(Rect2(r.position + Vector2(0, 110), Vector2(r.size.x, 3)), Desenho.OCRE)
	_texto(letra, r.position + Vector2(0, 132), d.nome, 19 if d.nome.length() < 12 else 16, Desenho.VIDRADO, r.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	var falta: float = 1.0 - minf(1, p.energia[0] / d.custo)
	if falta > 0:
		draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y * falta)), Color(Desenho.FUNDO, 0.55))
	draw_circle(r.position + Vector2(14, 14), 17, Desenho.FUNDO)
	draw_circle(r.position + Vector2(14, 14), 14, Desenho.OCRE)
	_texto(titulo, r.position + Vector2(0, 22), str(d.custo), 22, Desenho.FUNDO, 28, HORIZONTAL_ALIGNMENT_CENTER)
	_texto(letra, r.position + Vector2(r.size.x - 18, 20), str(i + 1), 17, Desenho.COBALTO)

func _energia(r: Rect2) -> void:
	draw_rect(r.grow(4), Desenho.COBALTO)
	var w := r.size.x / 10
	for i in 10:
		var c := Rect2(r.position + Vector2(i * w + 2, 2), Vector2(w - 4, r.size.y - 4))
		draw_rect(c, Color(Desenho.FUNDO, 0.8))
		var k := clampf(p.energia[0] - i, 0, 1)
		draw_rect(Rect2(c.position, Vector2(c.size.x * k, c.size.y)), Desenho.OCRE if k >= 1 else Desenho.OCRE.darkened(0.35))
	_texto(letra, r.position - Vector2(0, 12), "Energia  %d" % floori(p.energia[0]), 22, Desenho.VIDRADO)
