extends SceneTree
## Mede o peso de uma partida cheia, com ecrã, e quanto pára o jogo ao entrar cada figura.
## godot --path . -s res://testes/peso.gd -- [--maximos] [--arena=1] [--estragos]
var n := 0
var j: Node
var t := 0
var medidas: Array[float] = []

func _initialize() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	Preparacao.imediata = true
	root.add_child(j)

func _process(_d: float) -> bool:
	n += 1
	var agora := Time.get_ticks_usec()
	if n == 3:
		j.set_process(false)
	if n == 8:
		j._comecar("vivo")
		if _arena() > 0:
			j.arena.cenario.vestir(_arena())
		j.p.eventos.clear()
		j.arena.cenario._vista = 0.0
		for x in [["craque", 0, 11.5, 10.0], ["padeira", 0, 13.0, 3.0], ["mister", 1, 18.6, 10.4], ["fadista", 1, 20.0, 3.0], ["viriato", 0, 9.0, 7.0], ["adamastor", 1, 21.5, 11.0], ["galo", 0, 13.5, 6.0], ["caretos", 1, 18.4, 4.6], ["caretos", 1, 19.4, 5.6], ["caretos", 1, 19.4, 4.0], ["sardinhas", 0, 12.4, 11.6], ["sardinhas", 0, 13.0, 12.2], ["sardinhas", 0, 12.0, 12.6], ["caravela", 0, 7.0, 3.6]]:
			var a := Time.get_ticks_usec()
			var u: Tropa = j.p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
			j.arena._mostrar(u, 0.03)
			print("entrada %s %d: %.1f ms" % [x[0], x[1], (Time.get_ticks_usec() - a) / 1000.0])
	if n == 9 and OS.get_cmdline_user_args().has("--estragos"):  # as seis torres perto do fim, o pior caso
		for u in j.p.tropas:
			if u.torre:
				u.vida = u.d.vida * 0.2
	if n >= 8:
		j.arena.avancar(1.0 / 30)
		if n > 12:
			medidas.append((agora - t) / 1000.0)
	t = agora
	if n == 20:
		medidas.sort()
		var info := func(x): return Performance.get_monitor(x)
		print("imagem %.0f ms | triângulos %d | desenhos %d | objetos %d | vídeo %.0f MB (texturas %.0f, malhas %.0f)" % [medidas[medidas.size() / 2],
			info.call(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), info.call(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), info.call(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			info.call(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, info.call(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, info.call(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
		root.get_texture().get_image().save_png("/tmp/peso.png")
		return true
	return false

## Número da arena pedida em --arena=, a contar do zero.
func _arena() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			return int(a.get_slice("=", 1))
	return 0
