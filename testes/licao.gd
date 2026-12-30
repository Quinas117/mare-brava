extends SceneTree
## Joga a lição inteira, sem ecrã, pelo mesmo caminho que o rato: cada passo, os enganos e o fim.
## Corre com: godot --headless --path . -s res://testes/licao.gd
const DT := 1.0 / 30
var j: Node
var falhas := 0
var t := 0.0
var ditas := []

func _initialize() -> void:
	Preparacao.imediata = true
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

## Avança até à fase pedida; devolve se lá chegou a tempo.
func _ate(fase: String, limite: float) -> bool:
	var de := t
	while j.licao != null and j.licao._fase != fase and t - de < limite:
		j._process(DT)
		t += DT
	return j.licao != null and j.licao._fase == fase

func _largar(carta: String, onde: Vector2) -> bool:
	j._escolher(j.p.mao[0].find(carta))
	if j.mao.escolhida < 0:
		return false
	j._largar(j.arena.ecra(onde))
	var foi: bool = j.mao.escolhida < 0
	j._escolher(-1)
	return foi

func _partida(faixa: float) -> void:
	print("--- ataque pela ponte ", faixa)
	t = 0.0
	ditas.clear()
	j._licao()
	j.licao.disse.connect(func(n: String): ditas.append(n))
	for i in 60:
		j._process(DT)
	_ver(j.p.energia[0] == 5.0, "o campo espera pela primeira carta")
	_ver(not _largar("padeira", Vector2(9, 7)), "a Padeira não entra antes da vez")
	_ver(not _largar("craque", Vector2(22, 3)), "o Craque não entra do lado de lá")
	_ver(_largar("craque", Vector2(10, faixa)), "o Craque entra")
	_ver(_ate("defender", 25), "os Caretos chegam à nossa margem")
	_ver(not _largar("padeira", Vector2(4, 13.0 if j.licao._meio().y < 7 else 1.0)), "a Padeira não entra longe deles")
	_ver(_largar("padeira", (j.licao._meio() + Vector2(-1.2, 0))), "a Padeira entra ao pé deles")
	_ver(_ate("curar", 25), "a Padeira vence")
	var pa: Tropa = j.licao._padeira
	var antes := pa.vida
	_ver(not _largar("pastel", Vector2(pa.pos.x - 6, pa.pos.y)), "o Pastel não cai longe da Padeira")
	_ver(_largar("pastel", pa.pos) and pa.vida > antes, "o Pastel cura-a")
	_ver(_ate("atacar", 6), "segue-se o ataque")
	while j.p.energia[0] < 6:
		j._process(DT)
		t += DT
	_ver(_largar("adamastor", Vector2(13.5, faixa)), "o Adamastor entra")
	while j.licao._fase == "apoiar" and j.p.energia[0] < 4:
		j._process(DT)
		t += DT
	if j.licao._fase == "apoiar":
		if faixa != 7.0:
			_ver(not _largar("craque", Vector2(12, 14 - faixa)), "o Craque não entra na outra ponte")
		_ver(_largar("craque", Vector2(12, faixa)), "o Craque entra atrás")
	_ver(_ate("castelo", 60), "cai a guarita aos %.0f s" % t)
	while not j.p.acabou and t < 240:
		j._process(DT)
		t += DT
	_ver(j.p.acabou and j.p.vencedor == 0, "cai o castelo aos %.0f s" % t)
	_ver(j.licao == null and not j.a_jogar, "a lição acaba")
	print("falas: ", ditas)

func _correr() -> void:
	await process_frame
	j.set_process(false)
	_partida(2.5)
	_partida(11.5)
	_partida(7.0)
	# sem fazer mais nada, a tropa que cai é reposta e o relógio não acaba com a lição
	j._licao()
	_largar("craque", Vector2(10, 2.5))
	_ate("defender", 25)
	_largar("padeira", j.licao._meio())
	j.licao._padeira.vida = 1.0
	_ver(_ate("respirar", 5) and _ate("defender", 20) and j.p.mao[0].has("padeira") and j.p.energia[0] >= 4, "se a Padeira cair, o passo recomeça com a carta e a energia")
	for i in 30 * 300:
		j._process(DT)
	_ver(j.licao != null and not j.p.acabou, "cinco minutos parado não acabam a lição")
	j._pausa()
	_ver(j.menus.aberto() and not j.a_jogar, "há pausa")
	j._continuar()
	_ver(j.a_jogar and j.licao != null, "e volta-se à lição")
	j._menu_inicial()
	_ver(j.licao == null and not j.p.licao, "sair volta ao jogo normal")
	j._comecar("calmo")
	for i in 90:
		j._process(DT)
	_ver(j.p.t > 2.5 and not j.balao.visible, "na partida normal o relógio anda e não há balão")
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
