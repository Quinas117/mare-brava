extends SceneTree
## Tira uma sequência de imagens do remate do Craque.
var n := 0
var j: Node
func _initialize() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	Preparacao.imediata = true
	root.add_child(j)
func _process(_d: float) -> bool:
	n += 1
	if n == 4:
		j._comecar("calmo")
		j.set_process(false)
		j.arena.cenario._vista = 0.0
		j.p._nova("craque", Cartas.CARTAS.craque, 0, Vector2(20, 7))
		j.p._nova("viriato", Cartas.CARTAS.viriato, 0, Vector2(20.3, 9))
		j.p._nova("padeira", Cartas.CARTAS.padeira, 0, Vector2(22.6, 5.2))
		var a: Tropa = j.p._nova("adamastor", Cartas.CARTAS.adamastor, 1, Vector2(23.6, 7))
		a.vida = 9999
		for i in 60:
			j.p.passo()
			j.arena.avancar(1.0 / 30)
		j.arena.cenario.camara.look_at_from_position(Vector3(21.5, 9, 18), Vector3(21.5, 0.6, 7))
	if n >= 5:
		var k := n - 5
		if k >= 12:
			return true
		for i in 4:
			j.p.passo()
			j.arena.avancar(1.0 / 30)
		j.arena.cenario.camara.look_at_from_position(Vector3(21.5, 9, 18), Vector3(21.5, 0.6, 7))
	if n >= 6:
		root.get_texture().get_image().save_png("/tmp/rem_%02d.png" % (n - 6))
	return false
