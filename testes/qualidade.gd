extends SceneTree
## Confirma que os gráficos baixam sozinhos quando o jogo não acompanha, e só nesse caso; que voltam a subir ao fim de umas partidas;
## e que o reinício da primeira abertura mantém as opções com que o jogo foi aberto. Correr com --audio-driver Dummy.
var n := 0
var j: Node
var falhas := 0

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

## Uma partida de um minuto, sem ou com descida.
func _partida(q: Qualidade, desce := false) -> void:
	q._todas = {"tempo": 60.0, "imagens": 3600, "pior": 0.02, "paragens": 0}
	if desce:
		q.baixar()
	q.relatar()

func _initialize() -> void:
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)

func _process(_d: float) -> bool:
	n += 1
	if n == 3:
		j._comecar("vivo")
		j.set_process(false)
		var q: Qualidade = j.qualidade
		q.testar = true
		q.a_medir = true
		var visto := []
		for i in 260:
			q._process(0.05)
			if visto.is_empty() or visto[-1] != [q.nivel, q.passo]:
				visto.append([q.nivel, q.passo])
		_ver(visto == [[1, 0], [1, 1], [1, 2], [1, 3], [0, 2]], "sem acompanhar, desce um degrau de cada vez: %s" % [visto])
		q.escolher(1)
		for i in 400:
			q._process(1.0 / 60)
		_ver(q.nivel == 1 and q.passo == 0, "fluido, não desce")
		_partida(q, true)
		_ver(q.passo == 1, "desceu um degrau")
		_partida(q)
		_ver(q.passo == 1, "uma partida boa não chega para subir")
		_partida(q)
		_ver(q.passo == 0, "duas chegam")
		_partida(q, true)
		for i in 3:
			_partida(q)
		_ver(q.passo == 1, "se voltou a descer logo, espera o dobro")
		_partida(q)
		_ver(q.passo == 0, "e depois volta a tentar")
		for i in 6:
			_partida(q)
		_ver(q.nivel == 1, "nunca sobe acima do que se escolheu")
		q.poupar_menu = true
		q.nivel = 2
		q._cenario._vista_alvo = 1.0
		q._reflexos()
		_ver(not q._mundo.ssr_enabled and not q._mundo.ssil_enabled, "nos menus poupa os reflexos")
		q._cenario._vista_alvo = 0.0
		q._reflexos()
		_ver(q._mundo.ssr_enabled and q._mundo.ssil_enabled, "na partida voltam")
		q.nivel = 0
		q._reflexos()
		_ver(not q._mundo.ssr_enabled, "nos leves nunca há")
		var a := Preparacao.argumentos()
		if AudioServer.get_driver_name() == "Dummy":
			_ver("Dummy" in a, "o reinício mantém o som desligado: %s" % [a])
		_ver(Array(OS.get_cmdline_user_args()).all(func(x: String) -> bool: return x in a), "e o que vem depois de --")
		print("falhas: %d" % falhas)
		quit(1 if falhas else 0)
		return true
	return false
