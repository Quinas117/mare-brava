extends SceneTree
## Confirma, sem ecrã, que só ficam em memória o cais e a arena que se está a ver, e que trocar depressa de ideias não estraga nada.
## godot --headless --path . -s res://testes/arenas.gd
var j: Node
var falhas := 0

func _initialize() -> void:
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _so(quais: Array) -> bool:
	var c: Cenario = j.arena.cenario
	for d: Dictionary in [c._fixos, c.vida._barcos, c.vida._ares]:
		if d.keys() != quais:
			return false
	if range(Arenas.DADOS.size()).any(func(i): return Realista._partidas.has(i) != Realista._arenas.has(i)):
		return false
	return quais.all(func(i): return Realista._arenas.has(i)) and range(Arenas.DADOS.size()).all(func(i): return i in quais or not Realista._arenas.has(i))

func _correr() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	await process_frame
	_ver(_so([0]), "ao abrir só há o cais")
	for qual in [1, 2, 3]:
		await j._na_arena(qual, j.menus.campanha)
		for i in 3:
			await process_frame
		_ver(j.arena.cenario.arena == qual and _so([0, qual]), "na arena %d há o cais e ela" % qual)
	_ver(j.menus.aberto(), "o menu abre depois da troca")
	await j._na_arena(0, j.menus.inicial)
	await process_frame
	_ver(j.arena.cenario.arena == 0 and _so([0]), "de volta ao menu, só o cais")
	j._na_arena(2, j.menus.campanha)
	await j._na_arena(3, j.menus.campanha)
	await create_timer(0.8).timeout
	_ver(j.arena.cenario.arena == 3 and _so([0, 3]), "dois pedidos seguidos: fica o último")
	j._na_arena(1, j.menus.campanha)
	await process_frame
	await j._na_arena(3, j.menus.campanha)
	await create_timer(0.8).timeout
	_ver(j.arena.cenario.arena == 3 and _so([0, 3]), "voltar atrás a meio da troca")
	print("falhas: %d" % falhas)
	j.free()
	quit(1 if falhas else 0)
