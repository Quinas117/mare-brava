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
	for u: Tropa in j.p.tropas:  # a vida desce: a torre muda de aspeto, e só na hora
		if not u.torre:
			continue
		var vistos := []
		for parte in [1.0, 0.51, 0.5, 0.26, 0.25, 0.01]:
			u.vida = u.d.vida * parte
			j.arena.avancar(0.03)
			vistos.append(_malhas(j.arena._tropas[u.id].fig))
		_ver(vistos[0] == vistos[1] and vistos[2] == vistos[3] and vistos[4] == vistos[5] and vistos[1] != vistos[2] and vistos[3] != vistos[4], "%s do lado %d: inteira, a meia vida e perto do fim" % [u.tipo, u.lado])
	for qual in [0, 1, 2, 3, Realista.DE_TERESA]:  # nada do que foi feito em estragos.py pode ficar por mostrar, e os formatos têm de ser iguais
		for tipo in Realista.TORRES if qual >= 0 else ["castelo"]:
			for lado in 2 if qual >= 0 else [1]:
				var t := Realista.torre(tipo, lado, qual)
				var antes := _malhas(t)
				var bem := true
				for fase in [1, 2]:
					Realista.estragar(t, fase)
					var depois := _malhas(t)
					var nome := "%s_%s_%d" % [tipo, "ab"[lado], fase]
					var feitas: int = Realista._partidas[qual].get_node(nome).get_child_count()
					var trocadas := 0
					for i in antes.size():
						trocadas += int(antes[i] != depois[i])
						bem = bem and antes[i].surface_get_format(0) & 0xFFFF == depois[i].surface_get_format(0) & 0xFFFF
					bem = bem and trocadas == feitas and feitas > 2
				Realista.estragar(t, 0)
				_ver(bem and _malhas(t) == antes, "arena %d, %s do lado %d: estragos completos" % [qual, tipo, lado])
				t.free()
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
