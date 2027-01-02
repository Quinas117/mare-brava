class_name Mapa
extends Control
## O mapa da campanha: um pergaminho em cima da mesa do castelo, com a caravela no sítio das taças que se têm.
## O fundo e os recortes são imagens já com a luz das velas (ferramentas/mapa). Aqui só se desenha o que muda:
## o caminho, o que está ganho, o que vem a seguir e a caravela.
## Com ele à vista, o 3D pára: não se vê e pesava.

const TAPA := 0.35        # segundos a aparecer e a desaparecer
const PAUSA := 0.9        # antes de a caravela largar
const NOITE := Color("351300")
const FEITO := Color("ca2708")
const AREIA := Color("e1c089")
const PONTINHO := Color("dcc7ae")
const FIO := Color("e4bc73")
const FIO_APAGADO := Color("c3ac8b")
const VELAS := [[Vector2(6, 8), 210.0], [Vector2(1272, 22), 210.0]]

var aberto := false
var vistas := 0.0:        # taças que se mostram; mudam aos poucos quando a caravela anda
	set(v):
		vistas = v
		_arrumar()
var _c: Campanha
var _topo := 0.0          # até onde já se chegou
var _salto := 0.0         # o que se acabou de ganhar cresce e volta ao tamanho
var _novo := -1           # taças do que se acabou de ganhar
var _fase := 0.0
var _rumo := 1.0          # 1 para a direita, -1 para a esquerda
var _sentido := 1.0       # -1 quando volta para trás
var _viagem: Tween
var _cortina: Tween
var _recortes: Texture2D
var _brilho := GradientTexture2D.new()
var _caminho := Camada.new(_pintar_caminho)
var _pulso := Camada.new(_pintar_pulso)
var _sitios := Camada.new(_pintar_sitios)
var _nau := Camada.new(_pintar_nau)
var _luz := Camada.new(_pintar_velas)

func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	visible = false
	set_process(false)
	var g := Gradient.new()
	g.set_color(0, Color.WHITE)
	g.set_color(1, Color(1, 1, 1, 0))
	_brilho.gradient = g
	_brilho.fill = GradientTexture2D.FILL_RADIAL
	_brilho.fill_from = Vector2(0.5, 0.5)
	_brilho.fill_to = Vector2(1.0, 0.5)
	_brilho.width = 128
	_brilho.height = 128
	var soma := CanvasItemMaterial.new()
	soma.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_luz.material = soma
	theme = Theme.new()
	theme.set_stylebox("panel", "TooltipPanel", Desenho.placa(Desenho.TINTA, 8, Color("c9a04a")))
	theme.set_font("font", "TooltipLabel", Menus.LETRA)
	theme.set_font_size("font_size", "TooltipLabel", 19)
	theme.set_color("font_color", "TooltipLabel", Desenho.VIDRADO)

func _ready() -> void:
	var fundo := TextureRect.new()
	fundo.name = "fundo"
	fundo.set_anchors_preset(PRESET_FULL_RECT)
	fundo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fundo.mouse_filter = MOUSE_FILTER_IGNORE
	fundo.texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(fundo)
	for x in [_caminho, _pulso, _sitios, _nau, _luz]:
		add_child(x)

## As imagens só se leem da primeira vez que se abre a campanha.
func mostrar(c: Campanha) -> void:
	_c = c
	if _recortes == null:
		_recortes = load("res://realista/mapa_recortes.webp")
		($fundo as TextureRect).texture = load("res://realista/mapa_fundo.webp")
	if _viagem != null:
		_viagem.kill()
	_salto = 0.0
	_sentido = 1.0
	_topo = c.recorde
	vistas = c.tacas
	if aberto:
		return
	aberto = true
	visible = true
	set_process(true)
	_correr_cortina()
	if Preparacao.imediata:
		modulate.a = 1.0
		get_viewport().disable_3d = true
		return
	_cortina.tween_property(self, "modulate:a", 1.0, TAPA * (1.0 - modulate.a))
	_cortina.tween_callback(func() -> void: get_viewport().disable_3d = true)

## O 3D volta logo, mas o mapa só se vai embora depois de a luz da arena assentar.
func esconder() -> void:
	if not aberto:
		return
	aberto = false
	if _viagem != null:
		_viagem.kill()
	get_viewport().disable_3d = false
	_correr_cortina()
	if Preparacao.imediata:
		_guardar()
		return
	_cortina.tween_interval(0.2)
	_cortina.tween_property(self, "modulate:a", 0.0, TAPA)
	_cortina.tween_callback(_guardar)

func _guardar() -> void:
	modulate.a = 0.0
	visible = false
	set_process(false)

func _correr_cortina() -> void:
	if _cortina != null:
		_cortina.kill()
	if not visible:
		modulate.a = 0.0
	_cortina = null if Preparacao.imediata else create_tween()

## A caravela vai das taças de antes às de agora. Se passar por alguma coisa nova, ela acende-se nesse momento.
func andar(de: int, ate: int) -> void:
	if ate > de and _c.recorde == ate:
		_topo = de
	_sentido = -1.0 if ate < de else 1.0
	vistas = de
	if de == ate:
		return
	_viagem = create_tween()
	_viagem.tween_interval(PAUSA)
	_viagem.tween_method(_navegar, float(de), float(ate), 1.6).set_trans(Tween.TRANS_SINE)

func _navegar(t: float) -> void:
	if t > _topo:
		for s: Dictionary in MapaDados.SITIOS:
			if s.tacas > _topo and s.tacas <= t:
				_novo = s.tacas
				_salto = 1.0
				create_tween().tween_property(self, "_salto", 0.0, 0.55)
		_topo = t
	vistas = t

## Quando é que se vê cada coisa: ganha, a seguir, ou por ganhar.
func ganho(s: Dictionary) -> bool:
	return _topo >= s.tacas

func seguinte(s: Dictionary) -> bool:
	return s.tacas > _topo and s.tacas == _proximo()

func _proximo() -> int:
	var p := 0
	for s: Dictionary in MapaDados.SITIOS:
		if s.tacas > _topo and (p == 0 or s.tacas < p):
			p = s.tacas
	return p

## O sítio do caminho a que correspondem estas taças.
static func lugar(t: float) -> Vector2:
	for troco: Dictionary in MapaDados.TROCOS:
		if t < troco.ate:
			return _no_troco(troco, (t - troco.de) / (troco.ate - troco.de))
	return MapaDados.TROCOS[-1].pontos[-1]

static func _no_troco(troco: Dictionary, k: float) -> Vector2:
	var i: float = clampf(k, 0, 1) * (troco.pontos.size() - 1)
	var a := floori(i)
	return (troco.pontos[a] as Vector2).lerp(troco.pontos[mini(a + 1, troco.pontos.size() - 1)], i - a)

func _arrumar() -> void:
	if _c == null:
		return
	for x in [_caminho, _pulso, _sitios]:
		x.queue_redraw()
	var d := lugar(vistas + 1.0) - lugar(vistas - 1.0)
	if absf(d.x) > 0.05:
		_rumo = signf(d.x) * _sentido
	_nau.position = lugar(vistas)

func _process(dt: float) -> void:
	_fase += dt
	_nau.rotation = 0.05 * sin(_fase * 1.7)
	_nau.scale = Vector2(_rumo, 1.0) * (1.0 + 0.015 * sin(_fase * 2.3))
	_pulso.modulate.a = 0.72 + 0.28 * sin(_fase * 2.6)
	_luz.modulate.a = 0.75 + 0.15 * sin(_fase * 5.1) + 0.1 * sin(_fase * 8.7 + 1.0)
	if _salto > 0.0:
		_sitios.queue_redraw()

# --- pintura ---------------------------------------------------------------

func _pintar_caminho(t: Control) -> void:
	for troco: Dictionary in MapaDados.TROCOS:
		if troco.de == troco.ate and _topo < troco.ate:
			_pontear(t, troco.pontos)
			continue
		var k := clampf((_topo - troco.de) / maxf(troco.ate - troco.de, 1), 0, 1)
		var corte := floori(k * (troco.pontos.size() - 1))
		var meio := _no_troco(troco, k)
		if k < 1:
			_pontear(t, PackedVector2Array([meio]) + PackedVector2Array(troco.pontos.slice(corte + 1)))
		if k > 0:
			var feito := PackedVector2Array(troco.pontos.slice(0, corte + 1))
			if meio.distance_to(feito[-1]) > 0.1:
				feito.append(meio)
			if feito.size() > 1:
				t.draw_polyline(feito, Color(NOITE, 0.85), 6.4, true)
				t.draw_polyline(feito, AREIA, 4.2, true)
				_tracejar(t, feito)
	for s: Dictionary in MapaDados.SITIOS:
		t.draw_line(s.ponto, s.letreiro, NOITE, 2.6, true)
		t.draw_line(s.ponto, s.letreiro, FIO if ganho(s) else FIO_APAGADO, 1.2, true)
	for s: Dictionary in MapaDados.SITIOS:
		t.draw_circle(s.ponto, 6.5, NOITE, true, -1, true)
		t.draw_circle(s.ponto, 5.2, FIO, true, -1, true)
		t.draw_circle(s.ponto, 4.4, FEITO if ganho(s) else PONTINHO, true, -1, true)

## Pontos à mesma distância uns dos outros ao longo de uma linha.
static func _espacar(pontos: PackedVector2Array, passo: float) -> PackedVector2Array:
	var r := PackedVector2Array()
	var falta := passo / 2
	for i in range(1, pontos.size()):
		var a := pontos[i - 1]
		var l := a.distance_to(pontos[i])
		while falta <= l:
			r.append(a.lerp(pontos[i], falta / l))
			falta += passo
		falta -= l
	return r

func _pontear(t: Control, pontos: PackedVector2Array) -> void:
	for p in _espacar(pontos, 9.6):
		t.draw_circle(p, 2.9, Color(NOITE, 0.8), true, -1, true)
		t.draw_circle(p, 1.7, PONTINHO, true, -1, true)

func _tracejar(t: Control, pontos: PackedVector2Array) -> void:
	var p := _espacar(pontos, 4.0)
	for i in range(0, p.size() - 2, 4):
		t.draw_polyline(p.slice(i, i + 3), FEITO, 4.2, true)

func _clarao(t: Control, onde: Vector2, raio: float, cor: Color) -> void:
	t.draw_texture_rect(_brilho, Rect2(onde - Vector2.ONE * raio, Vector2.ONE * raio * 2), false, cor)

func _pintar_pulso(t: Control) -> void:
	for s: Dictionary in MapaDados.SITIOS:
		if seguinte(s):
			_clarao(t, s.get("halo", s.letreiro), s.get("raio", 62.0) * 1.15, Color(1.0, 0.84, 0.36, 0.95))

func _pintar_sitios(t: Control) -> void:
	for s: Dictionary in MapaDados.SITIOS:
		var sim := ganho(s)
		if s.has("halo") and not seguinte(s):
			_clarao(t, s.halo, s.raio, Color(0.96, 0.88, 0.72, 0.6 if sim else 0.28))
	for s: Dictionary in MapaDados.SITIOS:
		var sim := ganho(s)
		var k := 1.0 + 0.28 * sin(_salto * PI) if sim and s.tacas == _novo else 1.0
		if s.has("fig_sim"):
			_recorte(t, s.fig_sim if sim else s.fig_nao, k, s.letreiro)
		_recorte(t, s.fita_sim if sim or seguinte(s) else s.fita_nao, k, s.letreiro)

func _recorte(t: Control, r: Array, k: float, eixo: Vector2) -> void:
	t.draw_texture_rect_region(_recortes, Rect2(eixo + (r[1] - eixo) * k, r[0].size * 0.5 * k), r[0])

func _pintar_nau(t: Control) -> void:
	var tam := MapaDados.CARAVELA.size * 0.36
	_clarao(t, Vector2(0, tam.y * 0.3), tam.x * 0.75, Color(0.05, 0.12, 0.18, 0.55))
	t.draw_texture_rect_region(_recortes, Rect2(-tam / 2 - Vector2(0, tam.y * 0.14), tam), MapaDados.CARAVELA)

func _pintar_velas(t: Control) -> void:
	for v in VELAS:
		_clarao(t, v[0], v[1], Color(1.0, 0.55, 0.2, 0.16))

## O nome da carta ou da arena, ao passar com o rato.
func _get_tooltip(onde: Vector2) -> String:
	for i in range(MapaDados.SITIOS.size() - 1, -1, -1):
		var s: Dictionary = MapaDados.SITIOS[i]
		for parte in ["fita_sim", "fig_sim"]:
			if s.has(parte) and Rect2(s[parte][1], s[parte][0].size * 0.5).grow(-6).has_point(onde):
				return descrever(s)
	return ""

func descrever(s: Dictionary) -> String:
	if Cartas.CARTAS.has(s.id):
		return "%s: %s" % [Cartas.CARTAS[s.id].nome, "já é tua" if ganho(s) else "ganha-se às %d taças" % s.tacas]
	if s.id == "fim":
		return "O fim da campanha, às %d taças" % s.tacas
	var qual := ["cais", "douro", "serra", "vulcao"].find(s.id)
	return "Arena %d, %s" % [qual + 1, Arenas.DADOS[qual].nome] + ("" if ganho(s) else ": abre às %d taças" % s.tacas)

class Camada extends Control:
	var _pinta: Callable

	func _init(pinta: Callable) -> void:
		_pinta = pinta
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _draw() -> void:
		_pinta.call(self)
