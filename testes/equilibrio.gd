extends SceneTree
## Corre partidas computador contra computador, sem ecrã:
## godot --headless --path . -s res://testes/equilibrio.gd

func _jogo(semente: int, a: String, b: String) -> Dictionary:
	var g := [Adversario.NIVEIS[a].ganho, Adversario.NIVEIS[b].ganho]
	var r := RandomNumberGenerator.new()
	r.seed = semente
	var baralhos := [Adversario.baralho(r), Adversario.baralho(r)]
	var p := Partida.new(semente, baralhos, g)
	var ias := [Adversario.new(p, 0, a), Adversario.new(p, 1, b)]
	var n := 0
	while not p.acabou:
		ias[semente % 2].passo()
		ias[1 - semente % 2].passo()
		p.passo()
		for u in p.tropas:
			assert(is_finite(u.pos.x + u.pos.y + u.vida))
		p.eventos.clear()
		n += 1
		if n > 8400:  # 4 minutos e meio são 8100 passos
			push_error("partida sem fim %d" % semente)
			break
	return {"v": p.vencedor, "t": p.t, "baralhos": baralhos, "torres": p.pontos(0) + p.pontos(1)}

func _init() -> void:
	# depois de "--": nível A, nível B e primeira semente (para correr em paralelo)
	var arg := OS.get_cmdline_user_args()
	var pares := [["bravo", "bravo"], ["calmo", "vivo"], ["vivo", "bravo"]]
	if arg.size() >= 2:
		pares = [[arg[0], arg[1]]]
	var base := int(arg[2]) if arg.size() > 2 else 0
	for par in pares:
		var v := {0: 0, 1: 0, -1: 0}
		var t := 0.0
		var torres := 0
		var uso := {}
		for i in 60:
			var r := _jogo(base + i, par[0], par[1])
			v[r.v] += 1
			t += r.t
			torres += r.torres
			for l in 2:
				for c in r.baralhos[l]:
					if not uso.has(c):
						uso[c] = [0, 0]
					uso[c][1] += 1
					if r.v == l:
						uso[c][0] += 1
		print("%s x %s: %d-%d, empates %d, %.0f s, %.1f torres por jogo, vitórias e jogos por carta %s" % [par[0], par[1], v[0], v[1], v[-1], t / 60, torres / 60.0, uso])
	quit()
