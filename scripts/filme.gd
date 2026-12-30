class_name Filme
extends CanvasLayer
## Mostra as cenas de guiao.gd: mexe a câmara, põe as figuras e escreve as legendas por baixo. Salta-se com o botão, Esc, Enter ou espaço.

signal acabou

const FOLGA := 0.25  # segundos entre uma fala e a seguinte
var arena: Arena
var sons: Sons
var planos: Array
var _i := -1
var _t := 0.0
var _dura := 0.0
var _falas: Array = []   # as que faltam neste plano: [segundo em que começa, nome]
var _figuras := {}       # plano -> figuras
var _legenda := ""
var _folha: Folha
var _titulo: Label

func _init(a: Arena, s: Sons, quais: Array) -> void:
	arena = a
	sons = s
	planos = quais
	var feitas := {}  # a mesma figura serve em vários planos
	for i in planos.size():
		var usadas := []
		for f in planos[i].figuras:
			if not feitas.has(f[0]):
				feitas[f[0]] = Realista.figura(f[0], 1 if f[0] == "teresa" else 0, true)
				feitas[f[0]].hide()
				arena.add_child(feitas[f[0]])
			usadas.append(feitas[f[0]])
		_figuras[i] = usadas

func _ready() -> void:
	_folha = Folha.new(_pintar)
	add_child(_folha)
	_titulo = Label.new()
	_titulo.text = "Maré\nBrava"
	_titulo.add_theme_font_override("font", Menus.TITULO)
	_titulo.add_theme_font_size_override("font_size", 132)
	_titulo.add_theme_constant_override("line_spacing", -50)
	_titulo.add_theme_color_override("font_color", Desenho.CARTA)
	_titulo.add_theme_color_override("font_shadow_color", Color(Desenho.TINTA, 0.45))
	_titulo.add_theme_constant_override("shadow_offset_y", 5)
	_titulo.add_theme_constant_override("shadow_outline_size", 14)
	_titulo.position = Vector2(64, 40)
	_titulo.hide()
	add_child(_titulo)
	add_child(Saltar.new("Saltar", acabar))
	_seguinte()

func _seguinte() -> void:
	if _i >= 0:
		for f in _figuras[_i]:
			f.hide()
	_i += 1
	if _i >= planos.size():
		acabar()
		return
	var x: Dictionary = planos[_i]
	for k in x.figuras.size():
		var d: Array = x.figuras[k]
		var f: Node3D = _figuras[_i][k]
		f.position = Vector3(d[1], d[2], d[3])
		f.rotation_degrees.y = d[4]
		var ap: AnimationPlayer = f.get_meta("anim")
		if ap.current_animation != d[5]:
			ap.play(d[5])
			ap.seek(k * 0.37)
		f.show()
	_t = 0.0
	_falas.clear()
	var quando := 0.6 if _i == 0 else 0.15
	for nome in x.falas:
		_falas.append([quando, nome])
		quando += sons.duracao(nome) + FOLGA
	_dura = x.get("dura", quando)
	_escrever("")
	if x.get("titulo", false):
		_titulo.show()
		_titulo.modulate.a = 0.0
		_titulo.create_tween().tween_property(_titulo, "modulate:a", 1.0, 0.5)
	_filmar()

func _filmar() -> void:
	var x: Dictionary = planos[_i]
	var k := smoothstep(-0.15, 1.15, _t / _dura)
	arena.cenario.plano = [(x.de as Vector3).lerp(x.ate, k), x.olhar, x.fov]

func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	_t += dt
	if not _falas.is_empty() and _t >= _falas[0][0]:
		var nome: String = _falas.pop_front()[1]
		sons.dizer(nome)
		_escrever(nome)
	for f in _figuras[_i]:
		f.get_meta("anim").advance(dt)
	if _t >= _dura:
		_seguinte()
	else:
		_filmar()

func _escrever(nome: String) -> void:
	_legenda = nome
	_folha.mostrar([nome])

func _pintar(onde: Folha) -> void:
	if _legenda == "":
		return
	var some := Color(Desenho.TINTA, 0.0)
	var fundo := Color(Desenho.TINTA, 0.88)
	onde.draw_polygon([Vector2(0, 520), Vector2(1280, 520), Vector2(1280, 720), Vector2(0, 720)], [some, some, fundo, fundo])
	onde.draw_string(Menus.TITULO, Vector2(0, 628), Guiao.NOMES[_legenda.rstrip("0123456789")], HORIZONTAL_ALIGNMENT_CENTER, 1280, 22, Desenho.SOL)
	onde.draw_multiline_string(Menus.LETRA, Vector2(170, 662), Guiao.FALAS[_legenda], HORIZONTAL_ALIGNMENT_CENTER, 940, 28, 2, Desenho.VIDRADO)

## Arruma tudo e avisa. Também serve para saltar.
func acabar() -> void:
	if is_queued_for_deletion():
		return
	sons.calar_dizer()
	var vistas := {}
	for lista in _figuras.values():
		for f: Node3D in lista:
			if not vistas.has(f):
				vistas[f] = true
				f.show()
				arena.remove_child(f)
				Realista.recolher(f)
	set_process(false)
	queue_free()
	acabou.emit()
