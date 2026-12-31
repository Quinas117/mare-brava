extends SceneTree
## Mede como joga o computador, sem ecrã: que cartas usa, quanto tempo fica parado e quem ganha a quem.
## godot --headless --path . -s res://testes/adversario.gd -- bravo bravo 0 120
## Depois de "--": nível A, nível B, primeira semente e número de partidas. O nível "parado" nunca joga nada.

## Sem nada depois de "--" só verifica que nenhuma mão o deixa parado; sai com código 1 se falhar.
func _verificar() -> void:
	var falhas := 0
	for caso in [["só feitiços e edifícios na mão", ["eletrico", "queijo", "francesinha", "caravela"]], ["uma carta cara na mão", ["viriato", "eletrico", "queijo", "caravela"]]]:
		for nivel in Adversario.NIVEIS:
			var p := Partida.new(5, [Cartas.BARALHO, Cartas.BARALHO])
			p.mao[1] = caso[1].duplicate()
			p.fila[1] = ["caretos", "craque", "pastel", "mister"]
			var ia := Adversario.new(p, 1, nivel)
			while p.mao[1] == caso[1] and p.t < 40:
				ia.passo()
				p.passo()
			var ok: bool = p.t < 40
			falhas += int(not ok)
			print("%s %s, com %s" % ["ok      " if ok else "FALHOU  ", nivel, caso[0]])
	quit(1 if falhas else 0)

func _init() -> void:
	var arg := OS.get_cmdline_user_args()
	if arg.is_empty():
		_verificar()
		return
	var niveis := [arg[0], arg[1]] if arg.size() >= 2 else ["bravo", "bravo"]
	var base := int(arg[2]) if arg.size() > 2 else 0
	var jogos := int(arg[3]) if arg.size() > 3 else 60
	var ganhou := [0, 0, 0]
	var cheia := [0.0, 0.0]    # segundos parado com 9 ou mais de energia
	var seguido := [0.0, 0.0]  # a maior espera seguida nesse estado
	var duracao := 0.0
	var vezes := [{}, {}]      # vezes que cada lado jogou cada carta
	var baralhos := [{}, {}]   # partidas em que a tinha no baralho
	var vitorias := {}
	for i in jogos:
		var semente := base + i
		var r := RandomNumberGenerator.new()
		r.seed = semente
		var b := [Adversario.baralho(r), Adversario.baralho(r)]
		var p := Partida.new(semente, b, niveis.map(func(n): return Adversario.NIVEIS[n].ganho if n != "parado" else 1.0))
		var ias := [0, 1].map(func(l): return Adversario.new(p, l, niveis[l]) if niveis[l] != "parado" else null)
		var agora := [0.0, 0.0]
		while not p.acabou:
			for k in 2:
				var l: int = (semente + k) % 2
				if ias[l] == null:
					continue
				var mao: Array = p.mao[l].duplicate()
				ias[l].passo()
				for c in mao.size():
					if p.mao[l][c] != mao[c]:
						vezes[l][mao[c]] = vezes[l].get(mao[c], 0) + 1
				if p.energia[l] >= 9.0:
					cheia[l] += Partida.PASSO
					agora[l] += Partida.PASSO
					seguido[l] = maxf(seguido[l], agora[l])
				else:
					agora[l] = 0.0
			p.passo()
			p.eventos.clear()
		duracao += p.t
		ganhou[p.vencedor if p.vencedor >= 0 else 2] += 1
		for l in 2:
			for c in b[l]:
				baralhos[l][c] = baralhos[l].get(c, 0) + 1
				if p.vencedor == l:
					vitorias[c] = vitorias.get(c, 0) + 1
	# uma linha em JSON, para se poderem somar várias corridas
	print("DADOS ", JSON.stringify({"niveis": niveis, "jogos": jogos, "ganhou": ganhou, "cheia": cheia, "seguido": seguido, "duracao": duracao, "vezes": vezes, "baralhos": baralhos, "vitorias": vitorias}))
	quit()
