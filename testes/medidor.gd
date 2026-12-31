extends Node
## Só para cópias de medir, com outro nome de projeto: posto como autoload, percorre o jogo sozinho e escreve o que demorou em user://medidas.txt.
var j: Node
var antes := 0
var tempos: Array[float] = []
var c0 := []
var f: FileAccess
func _init() -> void:
	var o := ConfigFile.new()
	if o.load("user://opcoes.cfg") != OK:
		o.set_value("som", "mudo", true)
		o.set_value("jogo", "apresentado", true)
		o.set_value("graficos", "nivel", 2)
		o.set_value("graficos", "afinacao", 2)
		o.set_value("ecra", "inteiro", true)
		o.save("user://opcoes.cfg")
	AudioServer.set_bus_mute(0, true)
func _escreve(t: String) -> void:
	f = FileAccess.open("user://medidas.txt", FileAccess.READ_WRITE if FileAccess.file_exists("user://medidas.txt") else FileAccess.WRITE)
	f.seek_end()
	f.store_line("%.1f | %6.1f s | %s" % [Time.get_unix_time_from_system(), Time.get_ticks_msec() / 1000.0, t])
	f.close()
func _comp() -> Array:
	var r := []
	for i in [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]:
		r.append(int(Performance.get_monitor(i)))
	return r
func _process(_d: float) -> void:
	Engine.max_fps = 0
	AudioServer.set_bus_mute(0, true)
	var t := Time.get_ticks_usec()
	if antes: tempos.append((t - antes) / 1000.0)
	antes = t
func _fecha(nome: String) -> void:
	var l := tempos.duplicate(); tempos.clear()
	if l.is_empty(): return
	var soma := 0.0
	for x in l: soma += x
	l.sort()
	var c := _comp()
	var d := []
	for i in 5: d.append(c[i] - (c0[i] if c0 else 0))
	c0 = c
	_escreve("%-34s %5.0f imagens/s, pior %6.0f ms, 2.a pior %5.0f, acima de 30 ms: %d | preparados %s | placa %.0f MB, %.2f M triangulos" % [nome, l.size() / soma * 1000, l[-1], l[-2] if l.size() > 1 else 0.0, l.filter(func(x): return x > 30).size(), d, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
func _espera(s: float) -> void:
	await get_tree().create_timer(s).timeout
## Tira uma coisa de cada vez ao menu, para ver qual pesa.
func _culpados() -> void:
	var m: Environment = j.arena.cenario.mundo.environment
	for k in ["sdfgi_enabled", "ssil_enabled", "ssr_enabled", "ssao_enabled", "glow_enabled"]:
		m.set(k, false); await _espera(1); tempos.clear(); await _espera(1.5); _fecha("menu sem " + k); m.set(k, true)
	var outros := {
		"mar dos menus": func(x): j.menus.mare.self_modulate.a = 1.0; j.menus.mare.process_mode = PROCESS_MODE_INHERIT if x else PROCESS_MODE_DISABLED; j.menus.mare.visible = x,
		"sombras do sol": func(x): j.arena.cenario.sol.shadow_enabled = x,
		"suavizar contornos": func(x): get_viewport().msaa_3d = Viewport.MSAA_4X if x else Viewport.MSAA_DISABLED,
		"luz dentro da pele": func(x): RenderingServer.sub_surface_scattering_set_quality(RenderingServer.SUB_SURFACE_SCATTERING_QUALITY_MEDIUM if x else RenderingServer.SUB_SURFACE_SCATTERING_QUALITY_DISABLED),
		"todo o 3D": func(x): get_viewport().disable_3d = not x}
	for k in outros:
		outros[k].call(false); await _espera(1); tempos.clear(); await _espera(1.5); _fecha("menu sem " + k); outros[k].call(true)
	await _espera(1); tempos.clear()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_escreve("=== abriu %s, som %s, argumentos %s %s" % [ProjectSettings.get_setting("application/config/name"), AudioServer.get_driver_name(), OS.get_cmdline_args(), OS.get_cmdline_user_args()])
	await get_tree().process_frame
	j = get_tree().current_scene
	_escreve("som mudo %s" % j.sons.mudo)
	var prim: bool = j.preparacao._primeira
	while is_instance_valid(j.preparacao) and not j.preparacao.is_queued_for_deletion() and not j.preparacao._tarefas.is_empty(): await get_tree().process_frame
	_fecha("cortina: construir")
	while is_instance_valid(j.preparacao) and not j.preparacao.is_queued_for_deletion():
		if prim and int(Time.get_ticks_msec() / 1000.0) % 5 == 0: _fecha("cortina: placa (1.a vez)")
		await get_tree().process_frame
	_fecha("cortina: placa")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await _espera(3); _fecha("menu, primeiros 3 s")
	await _espera(5); _fecha("menu maximos")
	await _culpados()
	j.menus.escolher_baralho(); await _espera(2); _fecha("abrir baralho")
	j.menus.cartas(); await _espera(2); _fecha("abrir cartas")
	j.menus.inicial(); await _espera(1); _fecha("menu")
	for a in [1, 2, 3, 0]:
		var t := Time.get_ticks_msec()
		await j._na_arena(a, j.menus.campanha if a else j.menus.inicial)
		_fecha("troca para a arena %d (%d ms)" % [a, Time.get_ticks_msec() - t])
		await _espera(2); _fecha("arena %d" % a)
	for n in [1, 0, 2, 1, 2]:
		j.qualidade.escolher(n); await _espera(4); _fecha("graficos %s" % Qualidade.NOMES[n])
		await _espera(2); _fecha("   depois")
	j._comecar("bravo")
	var ia := Adversario.new(j.p, 0, "bravo")
	for i in 40:
		await _espera(1)
		if not j.a_jogar and not j.p.acabou: j._continuar()
		for k in 30: ia.passo()
		if i == 19: _fecha("partida maximos, 20 s")
	_fecha("partida maximos, 40 s")
	j.qualidade.baixar(); j.qualidade.baixar(); j.qualidade.baixar(); await _espera(2); _fecha("partida, desce contornos")
	j.qualidade.baixar(); await _espera(3); _fecha("partida, desce para equilibrados")
	for i in 3: j.qualidade.baixar()
	await _espera(3); _fecha("partida, desce para leves")
	j.qualidade.escolher(2)
	j._menu_inicial(); await _espera(6); _fecha("menu final")
	_escreve("=== fim")
	await _espera(4)
	get_tree().quit()
