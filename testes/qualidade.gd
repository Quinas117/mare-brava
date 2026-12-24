extends SceneTree
## Confirma que os gráficos baixam sozinhos quando o jogo não acompanha, e só nesse caso.
var n := 0
var j: Node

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
		print("degraus: ", visto, " baixou sozinho: ", visto.size() > 1)
		q.escolher(1)
		for i in 400:
			q._process(1.0 / 60)
		print("fluido não baixa: ", q.nivel == 1 and q.passo == 0)
		return true
	return false
