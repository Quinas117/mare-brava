extends SceneTree
## Fotografa só o ambiente, sem partida: godot --path . -s res://testes/ambiente.gd -- pasta [jogo] [menu] [canto] [cais] [canal] [margem] [--maximos] [--arena=1] [--estragos=2]
## Para outro sítio qualquer: nome=x,y,z,x,y,z,abertura (onde está a câmara, para onde olha e o ângulo).
var vistas := {
	"jogo": [Cenario.CAMARA, Cenario.OLHAR, 24.0],
	"menu": [Vector3(), Vector3(), 30.0],  # a de cada arena
	"canto": [Vector3(-3, 11, 13), Vector3(-0.5, 0, 4.0), 40.0],
	"cais": [Vector3(5, 9, 8), Vector3(4, 0.5, -2.0), 45.0],
	"canal": [Vector3(16, 9, 22), Vector3(16, 0, 12.5), 45.0],
	"margem": [Vector3(20, 6, 4), Vector3(14, 1.5, -8), 40.0],
	"ave": [Vector3(3.0, 5, 20), Vector3(3.0, 0.2, 14.8), 26.0],
	"cardume": [Vector3(9, 14, 24), Vector3(9, 0, 15.6), 26.0],
}
var n := 0
var cenario: Cenario
var pedidas: Array[String] = []
var pasta := "/tmp"

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var livre := a.get_slice("=", 1).split_floats(",")
		if livre.size() == 7:
			a = a.get_slice("=", 0)
			vistas[a] = [Vector3(livre[0], livre[1], livre[2]), Vector3(livre[3], livre[4], livre[5]), livre[6]]
		if vistas.has(a):
			pedidas.append(a)
		elif not a.begins_with("--"):
			pasta = a
	if pedidas.is_empty():
		pedidas.append("jogo")
	cenario = Cenario.new()
	root.add_child(cenario)
	for lado in 2:
		for t in [["guarita", 6.0, 2.5], ["guarita", 6.0, 11.5], ["castelo", 2.5, 7.0]]:
			var no := Realista.torre(t[0], lado, _arena())
			Realista.estragar(no, _fase())
			no.position = Vector3(t[1] if lado == 0 else 32.0 - t[1], 0, t[2])
			root.add_child(no)
	Preparacao.imediata = true

func _process(_dt: float) -> bool:
	n += 1
	if n == 1:
		if _arena() > 0:
			cenario.vestir(_arena())
		var q := Qualidade.new()
		root.add_child(q)
		q.montar(cenario)
	if n < 3:  # as texturas de ruído ainda se estão a fazer
		cenario.avancar(0.5, 1.0)
		OS.delay_msec(700)
		return false
	var v: Array = vistas[pedidas[(n - 3) / 2]]
	if pedidas[(n - 3) / 2] == "menu":
		v = [Arenas.DADOS[cenario.arena].camara, Arenas.DADOS[cenario.arena].olhar, Arenas.DADOS[cenario.arena].get("abertura", 30.0)]
	cenario.camara.fov = v[2]
	cenario.camara.look_at_from_position(v[0], v[1])
	if n % 2 == 0:
		root.get_texture().get_image().save_png("%s/amb_%s.png" % [pasta, pedidas[(n - 3) / 2]])
	return n == 2 + pedidas.size() * 2

## Estragos das torres pedidos em --estragos=: 0 inteiras, 1 a meia vida, 2 perto do fim.
func _fase() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--estragos="):
			return int(a.get_slice("=", 1))
	return 0

## Número da arena pedida em --arena=, a contar do zero.
func _arena() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			return int(a.get_slice("=", 1))
	return 0
