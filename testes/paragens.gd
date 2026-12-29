extends SceneTree
## Confirma que a placa não tem de preparar materiais a meio de uma partida, que é o que faz o jogo parar.
## Precisa de ecrã: godot --resolution 320x180 --path . -s res://testes/paragens.gd [-- --douro]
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
	if n == 14:
		j.set_process(false)
		j._comecar("bravo")
		j.p = Partida.new(7, [["craque", "zepovinho", "caretos", "adamastor", "galo", "francesinha", "eletrico", "sebastiao"], ["sardinhas", "mister", "viriato", "sebastiao", "francesinha", "fadista", "caravela", "forcados"]], [2.5, 2.5])
		j.ia = Adversario.new(j.p, 1, "bravo")
		ia = Adversario.new(j.p, 0, "bravo")
		j.arena.p = j.p
		j.mao.p = j.p
	if n == 17:
		a_parar = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)
		por_tras = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)
	if n == 30 and OS.get_cmdline_user_args().has("--douro"):  # troca de arena já a contar
		j.arena.cenario.vestir(1)
	if n > 40 and n % 20 == 0 and j.qualidade.baixar():  # desce todos os degraus gráficos pelo caminho
		degraus += 1
	for i in 6:
		if not j.p.acabou:
			ia.passo()
			j._process(1.0 / 30)
			for u in j.p.tropas:
				if u.gesto > 0:
					vistos["manguito"] = true
				if u.segura != null:
					vistos["pega"] = true
			for c in [["molho", j.arena._pocas], ["nevoeiro", j.arena._nevoas]]:
				if not c[1].is_empty():
					vistos[c[0]] = true
	if n < 220 and not j.p.acabou:
		return false
	a_parar = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW) - a_parar
	por_tras = Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE) - por_tras
	print("materiais preparados a meio da partida: %d a parar, %d por trás; %d descidas de gráficos em %.0f s de jogo" % [a_parar, por_tras, degraus, j.p.t])
	print("efeitos desenhados: ", vistos.keys())
	quit(1 if a_parar > 0 or vistos.size() < 4 else 0)
	return true
