extends SceneTree
## Impressão digital de partidas inteiras: se as regras não mudaram, os números saem iguais.
## godot --headless --path . -s res://testes/rasto.gd -- [quantas partidas] [primeira semente]
func _init() -> void:
	var arg := OS.get_cmdline_user_args()
	var quantas := int(arg[0]) if arg.size() > 0 else 10
	var base := int(arg[1]) if arg.size() > 1 else 0
	var tempo := 0
	var passos := 0
	var pior := 0
	for s in range(base, base + quantas):
		var r := RandomNumberGenerator.new()
		r.seed = s
		var p := Partida.new(s, [Adversario.baralho(r), Adversario.baralho(r)], [2.0, 2.0])
		var ias := [Adversario.new(p, 0, "bravo"), Adversario.new(p, 1, "vivo")]
		var h := 17
		while not p.acabou:
			var a := Time.get_ticks_usec()
			ias[0].passo()
			ias[1].passo()
			p.passo()
			var gasto := Time.get_ticks_usec() - a
			tempo += gasto
			pior = maxi(pior, gasto)
			passos += 1
			for u in p.tropas:
				h = hash([h, u.id, u.pos, u.vida, u.espera, u.alvo.id if u.alvo != null else 0, u.balanco])
			for e in p.eventos:
				if e.tipo not in ["fala", "estrago"]:  # só som e aspeto
					h = hash([h, e])
			p.eventos.clear()
		print("partida %d: %08x, vencedor %d, %.1f s" % [s, h, p.vencedor, p.t])
	print("%d passos, %.3f ms por passo, pior %.2f ms" % [passos, tempo / 1000.0 / passos, pior / 1000.0])
	quit()
