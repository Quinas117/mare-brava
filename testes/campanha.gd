extends SceneTree
## Confirma, sem ecrã, as contas do modo campanha. Usa um ficheiro à parte para não mexer no progresso do jogador.
## godot --headless --path . -s res://testes/campanha.gd
const ONDE := "user://campanha_teste.cfg"
var falhas := 0

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _com(tacas: int, recorde := -1) -> Campanha:
	var c := Campanha.new(ONDE)
	c.tacas = tacas
	c.recorde = maxi(tacas, recorde)
	return c

func _init() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(ONDE))
	var c := Campanha.new(ONDE)
	_ver(c.tacas == 0 and c.arena() == 0 and c.nivel() == "calmo", "começa do zero, na primeira arena, com o bot calmo")
	_ver(c.trancadas().size() == 11 and c.baralho.all(c.tem) and Baralhos.valido(c.baralho), "começa com 8 cartas e 11 por ganhar")
	_ver(Campanha.PREMIOS.values().all(func(id: String) -> bool: return Cartas.CARTAS.has(id) and not Cartas.BARALHO.has(id)), "os prémios são as cartas fora do baralho inicial")
	_ver(c.acabar(1).depois == 0, "perder com zero taças não desce abaixo de zero")
	_ver(c.acabar(-1).depois == 0, "empatar não mexe")
	var r := c.acabar(0)
	_ver(r.depois == 30 and r.cartas.is_empty(), "ganhar dá 30")
	r = c.acabar(0)
	_ver(r.depois == 60 and r.cartas == ["sardinhas"] and c.tem("sardinhas"), "às 60 ganha as Sardinhas")
	r = c.acabar(1)
	_ver(r.depois == 45 and c.tem("sardinhas"), "perder tira 15, mas a carta fica")
	r = c.acabar(0)
	_ver(r.depois == 75 and r.cartas.is_empty(), "a mesma carta não se ganha duas vezes")
	c.baralho[0] = "sardinhas"
	c.guardar()
	var d := Campanha.new(ONDE)
	_ver(d.tacas == 75 and d.recorde == 75 and d.baralho == c.baralho, "o progresso e o baralho ficam guardados")
	_ver(_com(124).nivel() == "calmo" and _com(125).nivel() == "vivo" and _com(374).nivel() == "vivo" and _com(375).nivel() == "bravo", "o bot muda às 125 e às 375")
	c = _com(240)
	r = c.acabar(0)
	_ver(r.arena == 1 and c.arena() == 1 and r.cartas == ["francesinha"], "às 250 sobe à Arena 2 e ganha a Francesinha")
	c = _com(255)
	r = c.acabar(1)
	_ver(r.depois == 250 and c.arena() == 1 and r.arena == -1, "da Arena 2 já não se desce")
	_ver(_com(0).perda() == 0 and _com(10).perda() == 10 and _com(100).perda() == 15 and _com(250).perda() == 0 and _com(255).perda() == 5 and _com(1250).perda() == 0, "o que se diz que se perde é o que se perde")
	c = _com(740)
	r = c.acabar(0)
	_ver(r.depois == 770 and r.arena == 2 and not r.meta and r.cartas == ["queijo"], "às 750 sobe à Arena 3 e ganha o Queijo da Serra")
	r = c.acabar(1)
	r = c.acabar(1)
	_ver(r.depois == 750 and c.arena() == 2, "da Arena 3 já não se desce")
	c = _com(990)
	r = c.acabar(0)
	_ver(r.depois == 1020 and r.arena == 3 and c.arena() == 3 and not r.meta and r.cartas == ["baleeiro"] and c.trancadas().is_empty(), "às 1000 sobe à Arena 4 e ganha o Baleeiro, a última das 19 cartas")
	_ver(_com(0).proximo() == 60 and _com(420).proximo() == 550 and _com(550).proximo() == 750 and _com(750).proximo() == 1000 and _com(1000).proximo() == 1250 and _com(1250).proximo() == 0, "o próximo marco é a carta, a arena ou a meta")
	c = _com(1230)
	r = c.acabar(0)
	_ver(r.depois == 1250 and r.meta and c.completa(), "às 1250 chega à meta")
	r = c.acabar(1)
	_ver(r.depois == 1250 and not r.meta, "depois da meta as taças param, e o aviso só aparece uma vez")
	c = _com(500)
	c.guardar()
	d = Campanha.new(ONDE)
	r = d.acabar(0)
	_ver(d.arena() == 1 and r.antes == 500 and r.depois == 530 and not d.completa(), "quem já tinha as 500 da versão anterior continua a partir daí")
	_ver(Campanha.ARENAS.size() == Arenas.DADOS.size(), "cada arena tem as suas taças")
	c = _com(0)
	var vitorias := 0
	while c.arena() == 0:
		c.acabar(0)
		vitorias += 1
	var ate_arena := vitorias
	while not c.completa():
		c.acabar(0)
		vitorias += 1
	_ver(ate_arena == 9 and vitorias == 42, "9 vitórias até à Arena 2 e 42 até à meta")
	var sorte := RandomNumberGenerator.new()
	var bons := true
	for t in [0, 60, 120, 180, 250, 300, 340, 380, 420, 500, 550, 750, 1000]:
		c = _com(t)
		for i in 40:
			var b := Adversario.baralho(sorte, c.cartas_do_bot())
			bons = bons and Baralhos.valido(b) and b.all(func(id: String) -> bool: return id in c.cartas_do_bot())
	_ver(bons, "o bot tem sempre um baralho válido com as cartas da altura")
	var f := FileAccess.open(ONDE, FileAccess.WRITE)
	f.store_string("[campanha]\ntacas=9999\nrecorde=100\nbaralho=[\"sebastiao\",\"craque\"]\n")
	f.close()
	c = Campanha.new(ONDE)
	_ver(c.tacas == 100 and c.recorde == 100 and c.baralho == Cartas.BARALHO, "um ficheiro estragado não dá taças nem cartas")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(ONDE))
	print("falhas: ", falhas)
	quit(1 if falhas > 0 else 0)
