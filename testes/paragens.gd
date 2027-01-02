extends SceneTree
## Confirma que a placa não tem de preparar materiais a meio de uma partida, que é o que faz o jogo parar.
## Precisa de ecrã: godot --resolution 320x180 --path . -s res://testes/paragens.gd [-- --arena=1]
## Com -- --licao mede antes a apresentação, a lição e o fim, seguidos.
## "a parar" tem de dar 0. Se subir, falta desenhar o material novo em preparacao.gd ou guardá-lo em vez de o apagar.
var n := 0
var j: Node
var ia: Adversario
var a_parar := 0.0
var por_tras := 0.0
var degraus := 0
var vistos := {}  # efeitos que apareceram, para o teste não passar sem os ter desenhado

func _initialize() -> void:
	seed(7)
	Preparacao.imediata = true  # também deixa as opções do jogador em paz
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)

func _process(_d: float) -> bool:
	n += 1
	if n < 14:
		return false
	if OS.get_cmdline_user_args().has("--licao"):
		return _licao()
	if n == 14:
		j.set_process(false)
		j._comecar("bravo")
		j.p = Partida.new(7, [["craque", "zepovinho", "varina", "adamastor", "galo", "francesinha", "queijo", "sebastiao"], ["forcados", "baleeiro", "viriato", "sardinhas", "eletrico", "francesinha", "fadista", "caravela"]], [2.5, 2.5])
		j.p.t = Partida.DURACAO - 20.0  # para apanhar também o pôr do sol do minuto e meio final
		j.ia = Adversario.new(j.p, 1, "bravo")
		ia = Adversario.new(j.p, 0, "bravo")
		j.arena.p = j.p
		j.mao.p = j.p
		if _arena() > 0:  # como no jogo: a arena nova chega com o ecrã tapado, e só depois se conta
			Preparacao.trocar(j.arena, _arena())
	if n < 22:
		j.arena.avancar(0.0)
		return false
	if n == 22:
		a_parar = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)
		por_tras = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)
	if n == 24 or n == 30:  # ida e volta ao menu, que nos máximos desliga e liga os reflexos
		j.qualidade.poupar_menu = true
		j.arena.cenario._vista_alvo = 1.0 if n == 24 else 0.0
	if n > 40 and n % 20 == 12:  # no jogo isto acontece segundo e meio antes de descer
		j.qualidade.preparar_degrau()
	if n > 40 and n % 20 == 0 and j.qualidade.baixar():  # desce todos os degraus gráficos pelo caminho
		degraus += 1
	if n == 205:  # a festa da vitória, com os papelinhos
		j.p.vencedor = 0
		j.arena.festa.comecar(j.p)
		vistos["festa"] = true
	if n in [60, 100]:  # as torres passam pelas duas fases de estragos
		for u in j.p.tropas:
			if u.torre:
				u.vida = minf(u.vida, u.d.vida * (0.5 if n == 60 else 0.25))
				vistos["estragos %d" % n] = true
	if n == 110:  # um Baleeiro com alguém à distância do arpão: o resto da partida nem sempre lhe dá a ocasião
		j.p._nova("baleeiro", Cartas.CARTAS.baleeiro, 0, Vector2(6, 3))
		j.p._nova("viriato", Cartas.CARTAS.viriato, 1, Vector2(10, 3))
	for i in 6:
		if not j.p.acabou:
			ia.passo()
			j._process(1.0 / 30)
			for u in j.p.tropas:
				if u.gesto > 0:
					vistos["manguito"] = true
				if u.segura != null:
					vistos["pega"] = true
			for c in [["molho", j.arena._pocas], ["nevoeiro", j.arena._nevoas], ["queijo", j.p.rastos], ["arpao", j.arena._cordas]]:
				if not c[1].is_empty():
					vistos[c[0]] = true
	if n < 220 and not j.p.acabou:
		return false
	if j.arena.cenario.tarde > 0:
		vistos["tarde"] = true
	a_parar = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW) - a_parar
	por_tras = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE) - por_tras
	print("materiais preparados a meio da partida: %d a parar, %d por trás; %d descidas de gráficos em %.0f s de jogo" % [a_parar, por_tras, degraus, j.p.t])
	print("efeitos desenhados: ", vistos.keys())
	quit(1 if a_parar > 0 or vistos.size() < 10 else 0)
	return true

func _licao() -> bool:
	var agora := Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)
	if n == 14:
		j.set_process(false)
	if n == 17:
		a_parar = agora
		j._apresentar()
	if n < 18:
		return false
	for i in 4:
		j._process(0.1)
	if j.licao != null and j.filme == null and not vistos.has("licao"):
		vistos["licao"] = n
		j.p.energia[0] = 10.0
	if vistos.has("licao") and j.licao != null and j.filme == null:
		var de: int = n - vistos["licao"]
		if de == 6:
			for k in 4:  # uma de cada, as da mão da lição, e os Caretos dela
				j.p.energia[0] = 10.0
				j.p.jogar(0, 0, Vector2(9, 5) if k % 2 == 0 else Vector2(9, 13))
		if de == 60:
			j.p.torres(1)[2].vida = 0.0
			j.licao.parada = false
			j.licao._ir("cerco", 5)
	if j.filme != null:
		vistos["filme"] = true
	if n < 600 and not (vistos.has("licao") and j.menus.aberto()):
		return false
	print("apresentação, lição e fim: %d a parar em %d imagens; vistos %s, menu aberto %s" % [agora - a_parar, n, vistos.keys(), j.menus.aberto()])
	quit(1 if agora - a_parar > 0 or not j.menus.aberto() else 0)
	return true

## Número da arena pedida em --arena=, a contar do zero.
func _arena() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			return int(a.get_slice("=", 1))
	return 0
