class_name Preparacao
extends CanvasLayer
## Antes do menu, constrói todas as figuras e desenha uma vez cada material, atrás de uma cortina.
## Assim a placa gráfica já conhece tudo quando a partida começa.
## Enquanto constrói, o 3D está desligado: a placa prepara os materiais por trás e a água nunca pára. Só depois se desenha.
## Na primeira vez que uma versão corre, a placa tem de preparar os efeitos todos e fica com muita memória ocupada até o jogo fechar.
## Por isso, dessa vez, prepara as arenas todas e os três níveis gráficos, espera que a placa acabe e reinicia-se.
## Daí em diante só constrói o cais; as outras vêm quando fazem falta.

signal pronta
static var imediata := false  # os testes não esperam pela cortina
var castelo: Castelo      # o menu inicial
var fica_no_castelo := true  # falso quando a seguir vem a apresentação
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
var _ocupada := false    # à espera da placa
var _estufa: SubViewport
var _barra: Barra        # só da primeira vez
const VEZES := 6         # imagens de cada arena em cada nível, da primeira vez
## Níveis e passos que se desenham da primeira vez. O que a placa prepara depois do reinício fica-lhe na memória até o jogo fechar.
const NIVEIS := [[0, 2], [0, 0], [1, 0], [2, 0]]
const LIMITE := 90.0     # segundos ao fim dos quais já não espera mais pela placa
const RESERVA := {"sardinhas": 6, "caretos": 3, "forcados": 4}  # quantas entram de cada vez
const INICIO := 0.84  # a água já tapa o sítio do título
const CASTELO := -1      # em _quais, o menu inicial em vez de uma arena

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
	add_child(Menus.titulo_do_jogo())
	for x in [["A preparar o jogo, só desta vez.\nNo fim, reinicia-se sozinho." if _primeira else "A preparar a arena", letra, 24, 598.0 if _primeira else 640.0]]:
		var l := Label.new()
		l.text = x[0]
		l.add_theme_font_override("font", x[1])
		l.add_theme_font_size_override("font_size", x[2])
		l.add_theme_color_override("font_color", Desenho.CARTA)
		l.position = Vector2(Menus.X, x[3])
		add_child(l)
	if _primeira:
		_barra = Barra.new()
		_barra.position = Vector2(Menus.X, 680)
		_barra.size = Vector2(Menus.LARGURA, 10)
		add_child(_barra)
	_montra.position = Vector3(18.4, 1.0, 10.0)
	arena.add_child(_montra)
	if not imediata:
		get_viewport().disable_3d = true
		if Qualidade.pode_preparar():
			_estufa = Qualidade.atual.estufa(_primeira)
			add_child(_estufa)
	for id in Cartas.CARTAS:  # para o ecrã do baralho abrir sem soluço
		_tarefas.append(_retrato.bind(id))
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
	_tarefas.append(castelo.montar)
	for i in _quais:
		_tarefas.append(arena.cenario.construir.bind(i))
	_quais.append(CASTELO)
	_total = _tarefas.size()
	if imediata:
		ja()

func _retrato(id: String) -> void:
	CartaMenu.corte(Realista.retrato(id))
	Realista.janela(id)
	if Cartas.feitico(id):
		Realista.azulejo(id)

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
	_arena.festa.ensaiar(q)

## O que tem de ser igual para a placa já conhecer tudo: a versão do jogo e a placa.
static func _marca() -> String:
	return "%s %s" % [ProjectSettings.get_setting("application/config/version"), RenderingServer.get_video_adapter_name()]

static func _marca_guardada() -> String:
	var f := ConfigFile.new()
	f.load(Sons.FICHEIRO)
	return str(f.get_value("graficos", "preparado", ""))

## Troca de arena aos poucos, com o ecrã tapado e o 3D desligado, para a água não dar soluços. O modelo já tem de estar lido.
static func trocar(arena: Arena, qual: int) -> void:
	var arvore := arena.get_tree()
	var v := arena.get_viewport()
	var antes := v.disable_3d
	v.disable_3d = true
	var montra := Node3D.new()
	montra.position = Vector3(18.4, 1.0, 10.0)
	arena.add_child(montra)
	for lado in 2:
		var r := Realista.ruina(lado, qual)
		r.scale *= 0.25
		r.position.x = lado
		montra.add_child(r)
		await arvore.process_frame
	var t := Time.get_ticks_msec()
	for m in Realista._arenas[qual].find_children("*", "MeshInstance3D", true, false):  # o que demora são as texturas
		Realista.material(String(m.name).get_slice("__", 1))
		if Time.get_ticks_msec() - t > 6:
			await arvore.process_frame
			t = Time.get_ticks_msec()
	arena.cenario.construir(qual)
	await arvore.process_frame
	arena.cenario.vestir(qual)
	if Qualidade.pode_preparar():
		var e := Qualidade.atual.estufa()  # sem nada desenhado no ecrã, é ela que faz o motor preparar o que chegou
		arena.add_child(e)
		await Qualidade.sossego(arvore)
		e.queue_free()
	v.disable_3d = antes
	for i in 4:
		await arvore.process_frame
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
		Qualidade.atual.aplicar()
		_acabar()
		return
	OS.set_restart_on_exit(true, argumentos())
	get_tree().quit()

## Com que opções se abriu o jogo, para o reinício as manter. O motor não diz as que ele próprio leu (som, ecrã): essas veem-se pelo efeito.
static func argumentos() -> PackedStringArray:
	var a := PackedStringArray()
	if AudioServer.get_driver_name() == "Dummy":
		a.append_array(["--audio-driver", "Dummy"])
	var placa := RenderingServer.get_current_rendering_driver_name()
	if RenderingServer.get_current_rendering_method() != ProjectSettings.get_setting_with_override("rendering/renderer/rendering_method"):
		a.append_array(["--rendering-method", RenderingServer.get_current_rendering_method()])
	if placa != "" and placa != ProjectSettings.get_setting_with_override("rendering/rendering_device/driver"):
		a.append_array(["--rendering-driver", placa])
	var w := (Engine.get_main_loop() as SceneTree).root
	var normal := Vector2i(ProjectSettings.get_setting("display/window/size/viewport_width"), ProjectSettings.get_setting("display/window/size/viewport_height"))
	if w.mode == Window.MODE_WINDOWED and w.size != normal:
		a.append_array(["--resolution", "%dx%d" % [w.size.x, w.size.y]])
	a.append_array(OS.get_cmdline_args())
	if not OS.get_cmdline_user_args().is_empty():
		a.append("--")
		a.append_array(OS.get_cmdline_user_args())
	return a

func _process(dt: float) -> void:
	var t := Time.get_ticks_msec()
	while not _tarefas.is_empty() and Time.get_ticks_msec() - t < (8 if _primeira else 25):
		_tarefas.pop_front().call()
	var feito := 1.0 - float(_tarefas.size()) / _total
	_mare.cobertura = lerpf(INICIO, Mare.CHEIA, feito)
	if _barra != null:
		_barra.feito = 0.6 * feito + 0.4 * clampf(float(_imagens) / (_quais.size() * NIVEIS.size() * VEZES), 0, 1)
	if _tarefas.is_empty() and not _ocupada:
		_imagens += 1
		if _imagens == 1:
			await _esperar_pela_placa()
		if _primeira:  # cada arena em cada nível gráfico, uma de cada vez
			var qual := (_imagens - 1) / VEZES
			if qual >= _quais.size() * NIVEIS.size():
				_acabar_primeira(dt)
			elif (_imagens - 1) % VEZES == 0:
				var vista: int = _quais[qual % _quais.size()]
				castelo.mostrar(vista == CASTELO)
				if vista != CASTELO:
					_arena.cenario.vestir(vista)
				var n: Array = NIVEIS[qual / _quais.size()]
				if Qualidade.pode_preparar():
					Qualidade.atual.experimentar(n[0], n[1])
					_ocupada = true
					await Qualidade.sossego(get_tree())
					_ocupada = false
		elif _imagens == 6:
			castelo.mostrar(true)
		elif _imagens >= 12:
			_acabar()

func _esperar_pela_placa() -> void:
	_ocupada = true
	if _estufa != null:
		await Qualidade.sossego(get_tree())
		_estufa.queue_free()
	get_viewport().disable_3d = false
	_ocupada = false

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
	castelo.mostrar(fica_no_castelo)
	Qualidade.atual.poupar_menu = true
	pronta.emit()
	queue_free()

class Barra extends Control:
	var feito := 0.0:
		set(v):
			feito = maxf(feito, v)  # nunca anda para trás
			queue_redraw()

	func _draw() -> void:
		draw_style_box(Desenho.placa(Color(1, 1, 1, 0.16), 5), Rect2(Vector2.ZERO, size))
		draw_style_box(Desenho.placa(Desenho.SOL, 5), Rect2(Vector2.ZERO, Vector2(maxf(size.y, size.x * feito), size.y)))
