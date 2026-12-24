extends SceneTree
## Mede o jogo numa partida cheia, sempre igual, com ecrã:
## godot --fixed-fps 10 --path . -s res://testes/desempenho.gd -- pasta_para_imagens
## Com --headless mede só o código. Cada imagem mostrada avança três passos de 1/30 s.
var n := 0
var j: Node
var ia: Adversario
var antes := 0
var arranque := 0
var passos: Array[float] = []   # ms de código por imagem
var imagens: Array[float] = []  # ms totais por imagem
var soma := {"desenhos": 0.0, "triangulos": 0.0, "nos": 0.0}
var pasta := ""

func _initialize() -> void:
	seed(7)
	var arg := OS.get_cmdline_user_args()
	pasta = arg[0] if arg.size() > 0 else ""
	var a := Time.get_ticks_usec()
	j = load("res://cenas/principal.tscn").instantiate()
	Preparacao.imediata = true
	root.add_child(j)
	arranque = Time.get_ticks_usec() - a

func _process(_d: float) -> bool:
	n += 1
	if n == 3:
		j.set_process(false)
		if j.arena.cenario.camara == null:
			return true
	if n == 6:
		_foto("menu")
		seed(7)
		j._comecar("bravo")
		j.p = Partida.new(7, [["craque", "padeira", "caretos", "adamastor", "galo", "fadista", "eletrico", "sardinhas"], ["craque", "mister", "viriato", "adamastor", "galo", "fadista", "caravela", "pastel"]], [2.5, 2.5])
		j.ia = Adversario.new(j.p, 1, "bravo")
		ia = Adversario.new(j.p, 0, "bravo")
		j.arena.p = j.p
		j.mao.p = j.p
		j.arena.cenario._vista = 0.0
	if n > 6:
		var agora := Time.get_ticks_usec()
		if n > 8:
			imagens.append((agora - antes) / 1000.0)
			soma.desenhos += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			soma.triangulos += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
			soma.nos += Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
		antes = agora
		for i in 3:
			ia.passo()
			var a := Time.get_ticks_usec()
			j._process(1.0 / 30)
			passos.append((Time.get_ticks_usec() - a) / 1000.0)
		if n % 20 == 0:
			_foto(str(n))
	if n == (900 if DisplayServer.get_name() == "headless" else 170):
		var t := imagens.size()
		imagens.sort()
		var media: float = imagens.reduce(func(x, y): return x + y) / t
		var codigo: float = passos.reduce(func(x, y): return x + y) / passos.size()
		passos.sort()
		print("arranque %.0f ms | imagem: média %.1f, 99%% %.1f, pior %.1f ms | código: média %.2f, 99%% %.2f, pior %.1f ms" % [arranque / 1000.0, media, imagens[int(t * 0.99)], imagens[-1], codigo, passos[int(passos.size() * 0.99)], passos[-1]])
		print("desenhos %.0f | triângulos %.0f | nós %.0f | memória de vídeo %.1f MB | tropas %d, vencedor %d" % [soma.desenhos / t, soma.triangulos / t, soma.nos / t, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, j.p.tropas.size(), j.p.vencedor])
		return true
	return false

func _foto(nome: String) -> void:
	if pasta != "":
		root.get_texture().get_image().save_png("%s/%s.png" % [pasta, nome])
