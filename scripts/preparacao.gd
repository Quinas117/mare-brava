class_name Preparacao
extends CanvasLayer
## Antes do menu, constrói todas as figuras e desenha uma vez cada material, atrás de uma cortina.
## Assim a placa gráfica já conhece tudo quando a partida começa.
## Na primeira vez que uma versão corre, a placa tem de preparar os efeitos todos e fica com muita memória ocupada até o jogo fechar.
## Por isso, dessa vez, desenha as arenas todas, espera que a placa acabe e reinicia-se. Daí em diante só constrói o cais; as outras vêm quando fazem falta.

signal pronta
static var imediata := false  # os testes não esperam pela cortina
var _arena: Arena
var _montra := Node3D.new()
var _imagens := 0
var _tarefas: Array[Callable] = []
var _total := 1
var _mare := Mare.new()
var _quais := [0]        # arenas a construir
var _primeira := false   # se esta versão nunca correu neste computador
var _sossego := 0.0      # segundos desde que a placa preparou alguma coisa
var _espera := 0.0
var _preparados := -1
const VEZES := 12        # imagens de cada arena, da primeira vez
const LIMITE := 90.0     # segundos ao fim dos quais já não espera mais pela placa
const RESERVA := {"sardinhas": 6, "caretos": 3, "forcados": 4}  # quantas entram de cada vez
const INICIO := 0.42  # a água já tapa o sítio do título

func montar(arena: Arena, letra: Font) -> void:
	_arena = arena
	layer = 10
	_primeira = not imediata and OS.has_feature("template") and _marca_guardada() != _marca()
	if _primeira:
		_quais = range(Arenas.DADOS.size())
	# a água avança sobre a areia à medida que o trabalho anda
	var areia := ColorRect.new()
	areia.color = Desenho.AREIA
	areia.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(areia)
	_mare.cobertura = INICIO
	add_child(_mare)
	for x in [["Maré\nBrava", preload("res://fontes/titulo.woff2"), 116, 23.0], ["A preparar o jogo pela primeira vez. No fim, reinicia-se sozinho." if _primeira else "A preparar a arena", letra, 24, 640.0]]:
		var l := Label.new()
		l.text = x[0]
		l.add_theme_font_override("font", x[1])
		l.add_theme_font_size_override("font_size", x[2])
		l.add_theme_constant_override("line_spacing", -44)
		l.add_theme_color_override("font_color", Desenho.CARTA)
		l.position = Vector2(Menus.X, x[3])
		add_child(l)
	_montra.position = Vector3(18.4, 1.0, 10.0)
	arena.add_child(_montra)
	for lado in 2:
		for tipo in Realista.FIGURAS:
			for i in RESERVA.get(tipo, 2):
				_tarefas.append(Realista.reservar.bind(tipo, lado))
			_tarefas.append(_figura.bind(tipo, lado))
		for i in _quais:
			_tarefas.append(func(): _por(Realista.ruina(lado, i)))
			for tipo in Realista.TORRES:
				_tarefas.append(func(): _por(Realista.torre(tipo, lado, i)))
	_tarefas.append(func(): _por(Realista.castelo_de_teresa()))
	_tarefas.append(_efeitos)
	for i in _quais:
		_tarefas.append(arena.cenario.construir.bind(i))
	_total = _tarefas.size()
	if imediata:
		ja()

func _por(n: Node3D) -> void:
	n.scale *= 0.25
	n.position = Vector3(_montra.get_child_count() % 8 * 0.9 - 3.2, _montra.get_child_count() / 8 * 0.6, 0)
	_montra.add_child(n)

func _figura(tipo: String, lado: int) -> void:
	for capa in [null, _arena._clarao_leve, _arena._frio, _arena._quente, _arena._brio]:
		var f := Realista.figura(tipo, lado)
		Realista.cobrir(f, capa)
		_por(f)
	if lado == 0:
		_arena.sombra(tipo).visible = true

func _efeitos() -> void:
	for m in [_arena._malha_bola(), _arena._malha_nota(0), _arena._malha_nota(1), _arena._malha_tiro(0), _arena._malha_tiro(1)]:
		var n := MeshInstance3D.new()
		n.mesh = m
		_por(n)
	var ferro := MeshInstance3D.new()
	ferro.mesh = _arena._malha_tiro(0)
	ferro.material_override = Realista.material("ferro")
	_por(ferro)
	var q := _montra.position
	_arena._partir(q, 4, [Desenho.VIDRADO], 0.5, 0.1)
	_arena._nuvem(q, _arena.PO, 0.2, Vector3.ZERO, 1.0)
	_arena._abrir_anel(q, 0.5, Desenho.OCRE, 0.8)
	_arena._por_poca(q, 0.5, 0.8)
	_arena._por_nevoa(q, _arena.PO, 1.0, 0.8, 0.5, 0.0)
	_arena._estrela(q, 0.4, Desenho.OCRE)

## O que tem de ser igual para a placa já conhecer tudo: a versão do jogo e a placa.
static func _marca() -> String:
	return "%s %s" % [ProjectSettings.get_setting("application/config/version"), RenderingServer.get_video_adapter_name()]

static func _marca_guardada() -> String:
	var f := ConfigFile.new()
	f.load(Sons.FICHEIRO)
	return str(f.get_value("graficos", "preparado", ""))

## Desenha uma vez o que uma arena acabada de chegar só mostraria a meio da partida: as ruínas. Chamar com o ecrã tapado.
static func mostrar(arena: Arena, qual: int) -> void:
	var montra := Node3D.new()
	montra.position = Vector3(18.4, 1.0, 10.0)
	arena.add_child(montra)
	for lado in 2:
		var r := Realista.ruina(lado, qual)
		r.scale *= 0.25
		r.position.x = lado
		montra.add_child(r)
	for i in 4:
		await arena.get_tree().process_frame
	montra.queue_free()

## Reinicia quando a placa está há um segundo e meio sem preparar nada.
func _acabar_primeira(dt: float) -> void:
	var agora := 0
	for i in [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]:
		agora += RenderingServer.get_rendering_info(i)
	_sossego = _sossego + minf(dt, 0.1) if agora == _preparados else 0.0
	_preparados = agora
	_espera += dt
	if _sossego < 1.5 and _espera < LIMITE:
		return
	set_process(false)
	var f := ConfigFile.new()
	f.load(Sons.FICHEIRO)  # mantém as outras opções
	f.set_value("graficos", "preparado", _marca())
	if f.save(Sons.FICHEIRO) != OK or _marca_guardada() != _marca():  # sem isto guardado, reiniciava-se para sempre
		_acabar()
		return
	OS.set_restart_on_exit(true, OS.get_cmdline_args())
	get_tree().quit()

func _process(dt: float) -> void:
	var t := Time.get_ticks_msec()
	while not _tarefas.is_empty() and Time.get_ticks_msec() - t < 25:
		_tarefas.pop_front().call()
	var feito := 1.0 - float(_tarefas.size()) / _total
	_mare.cobertura = lerpf(INICIO, Mare.CHEIA, feito)
	if _tarefas.is_empty():
		_imagens += 1
		var vezes := VEZES if _primeira else 1
		if _imagens <= _quais.size() * vezes:  # desenha cada arena, acabando na primeira
			_arena.cenario.vestir(_quais[_quais.size() - 1 - (_imagens - 1) / vezes])
		elif _primeira:
			_acabar_primeira(dt)
		elif _imagens >= 6:
			_acabar()

## Faz tudo de uma vez, para os testes.
func ja() -> void:
	while not _tarefas.is_empty():
		_tarefas.pop_front().call()
	_acabar()

func _acabar() -> void:
	for n in _montra.get_children():
		if n.has_meta("anim"):
			_montra.remove_child(n)
			Realista.recolher(n)
	_montra.queue_free()
	set_process(false)
	pronta.emit()
	queue_free()
