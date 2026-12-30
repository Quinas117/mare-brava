extends SceneTree
## Fotografa a apresentação, o fim da lição e a própria lição, para se verem sem jogar.
## Precisa de ecrã: godot --resolution 1280x720 --path . -s res://testes/filme.gd -- <prefixo> [abertura fecho licao menus]
var j: Node
var pasta := ""

func _initialize() -> void:
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	_correr()

func _foto(nome: String) -> void:
	root.disable_3d = false
	for i in 3:
		await process_frame
	root.get_texture().get_image().save_png("%s%s.png" % [pasta, nome])
	root.disable_3d = true

## Vê cada plano a meio, sem esperar por ele.
func _planos(nome: String, quais: Array) -> void:
	var f := Filme.new(j.arena, j.sons, quais)
	j.add_child(f)
	f.set_process(false)
	for i in quais.size():
		f._t = f._dura / 2
		f._filmar()
		if not quais[i].falas.is_empty():
			f._escrever(quais[i].falas[0])
		for x in f._figuras[i]:
			x.get_meta("anim").advance(1.1)
		f._titulo.modulate.a = 1.0
		j.arena.avancar(0.01)
		await _foto("%s%d" % [nome, i + 1])
		if i < quais.size() - 1:
			f._seguinte()
	f.acabar()
	j.arena.cenario.plano = []

func _jogar(carta: String, onde: Vector2) -> void:
	j._escolher(j.p.mao[0].find(carta))
	j._largar(j.arena.ecra(onde))
	j._escolher(-1)

func _ate(fase: String) -> void:
	for i in 3000:
		if j.licao == null or j.licao._fase == fase:
			return
		j._process(1.0 / 30)

func _correr() -> void:
	var a := OS.get_cmdline_user_args()
	pasta = a[0]
	root.disable_3d = true
	for i in 3:
		await process_frame
	j.set_process(false)
	j.menus.mare.hide()
	j.menus.mare.set_process(false)
	if a.has("abertura"):
		j._palco(Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO]))
		j.p.licao = true
		j.menus._largar_painel()
		await _planos("abertura", Guiao.ABERTURA)
	if a.has("licao"):
		j._licao()
		j.arena.cenario._vista = 0.0
		for i in 150:
			j._process(1.0 / 30)
		await _foto("licao1")
		_jogar("craque", Vector2(10, 2.5))
		for i in 90:
			j._process(1.0 / 30)
		await _foto("licao2")
		_ate("defender")
		for i in 15:
			j._process(1.0 / 30)
		j._escolher(1)
		await _foto("licao3")
		_jogar("padeira", j.licao._meio())
		_ate("curar")
		await _foto("licao4")
		_jogar("pastel", j.licao._padeira.pos)
		_ate("atacar")
		for i in 180:
			j._process(1.0 / 30)
		_jogar("adamastor", Vector2(13.5, 2.5))
		for i in 45:
			j._process(1.0 / 30)
		_jogar("craque", Vector2(12, 2.5))
		_ate("castelo")
		for i in 200:
			j._process(1.0 / 30)
		await _foto("licao5")
	if a.has("fecho"):
		j._palco(Partida.new(1, [Cartas.BARALHO, Cartas.BARALHO]))
		j.p.licao = true
		j.menus._largar_painel()
		j.p.torres(1)[2].vida = 0.0
		j.p.passo()
		j._ouvir()
		for i in 60:
			j.arena.avancar(0.04)
		await _planos("fecho", Guiao.FECHO)
	if a.has("menus"):
		j._parar()
		j.menus.mare.show()
		j.menus.mare.set_process(true)
		for x in [["inicial", j.menus.inicial], ["aprender", j.menus.aprender], ["cartas", j.menus.cartas], ["fim", j.menus.fim_licao]]:
			x[1].call()
			await create_timer(1.2).timeout
			j.arena.avancar(1.0)
			await _foto("menu_" + x[0])
	quit()
