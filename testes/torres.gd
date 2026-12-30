extends SceneTree
## Confirma, sem ecrã, que cada arena tem as suas torres e ruínas, e que as torres mudam quando se troca de arena num menu.
## Corre com: godot --headless --path . -s res://testes/torres.gd
var falhas := 0

func _initialize() -> void:
	_correr()

func _ver(certo: bool, o_que: String) -> void:
	print("certo: " if certo else "FALHOU: ", o_que)
	if not certo:
		falhas += 1

func _malhas(no: Node) -> Array:
	return no.find_children("*", "MeshInstance3D", true, false).map(func(m: MeshInstance3D) -> Mesh: return m.mesh)

func _correr() -> void:
	Preparacao.imediata = true
	var j: Node = load("res://cenas/principal.tscn").instantiate()
	root.add_child(j)
	await process_frame
	j.set_process(false)
	for qual in [0, 1, 2, 3, 0]:
		j.arena.cenario.vestir(qual)
		j.arena.avancar(0.03)
		var certas := 0
		for u: Tropa in j.p.tropas:
			if u.torre:
				var modelo := Realista.torre(u.tipo, u.lado, qual)
				certas += int(_malhas(j.arena._tropas[u.id].fig) == _malhas(modelo))
				modelo.free()
		_ver(certas == 6, "%s: as seis torres são as desta arena (%d)" % [Arenas.DADOS[qual].nome, certas])
	for lado in 2:
		var vistas := []
		for qual in Arenas.DADOS.size():
			var r := Realista.ruina(lado, qual)
			var m := _malhas(r)
			_ver(not m.is_empty() and m not in vistas, "%s: ruínas próprias do lado %d" % [Arenas.DADOS[qual].nome, lado])
			vistas.append(m)
			r.free()
	print("falhas: ", falhas)
	quit(1 if falhas else 0)
