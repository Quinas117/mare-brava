extends SceneTree
## Fotografa as figuras realistas numa partida: godot --path . -s res://testes/realista.gd -- [--maximos]
var n := 0
var j: Node
const PERTO := [Vector3(15.5, 4.2, 18.5), Vector3(15.6, 1.7, 8.8), 30.0]

func _initialize() -> void:
	j = load("res://cenas/principal.tscn").instantiate()
	Preparacao.imediata = true
	root.add_child(j)

func _foto(nome: String) -> void:
	root.get_texture().get_image().save_png("/tmp/r_%s.png" % nome)

func _process(_d: float) -> bool:
	n += 1
	if n == 2:
		j.set_process(false)
		j._process(0.05)
	if n == 5:
		_foto("menu")
		j._comecar("vivo")
		j.arena.cenario._vista = 0.0
		for x in [["craque", 0, 11.5, 10.0], ["padeira", 0, 13.0, 3.0], ["mister", 1, 18.6, 10.4], ["fadista", 1, 20.0, 3.0], ["viriato", 0, 9.0, 7.0], ["adamastor", 1, 21.5, 11.0], ["galo", 0, 13.5, 6.0], ["caretos", 1, 18.4, 4.6], ["sardinhas", 0, 12.4, 11.6], ["sardinhas", 0, 13.0, 12.2], ["caravela", 0, 7.0, 3.6]]:
			j.p._nova(x[0], Cartas.CARTAS[x[0]], x[1], Vector2(x[2], x[3]))
	if n >= 6 and n < 10:
		for i in 12:
			j.ia.passo() if false else null
			j.p.passo()
			for e in j.p.eventos:
				j.arena.acontecer(e)
			j.p.eventos.clear()
			j.arena.avancar(1.0 / 30)
			j.mao.avancar(1.0 / 30)
	if n == 8 or n == 9:
		var c: Camera3D = j.arena.cenario.camara
		c.fov = PERTO[2]
		c.look_at_from_position(PERTO[0], PERTO[1])
	if n >= 7:
		_foto(str(n))
	return n == 10
