extends SceneTree
## Fotografa as torres inteiras e estragadas, lado a lado: godot --path . -s res://testes/estragos.gd -- pasta [--arena=1] [--teresa] [--lado=1] [--jogo]
## Da esquerda para a direita: inteira, a meia vida e perto do fim. --jogo: do ângulo da câmara do jogo.
var n := 0
var pasta := "/tmp"
var lado := 0
var arena := 0

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--arena="):
			arena = int(a.get_slice("=", 1))
		elif a.begins_with("--lado="):
			lado = int(a.get_slice("=", 1))
		elif not a.begins_with("--"):
			pasta = a
	var teresa := args.has("--teresa")
	var tipos: Array = ["castelo"] if teresa else ["guarita", "castelo"]
	var w := WorldEnvironment.new()
	w.environment = Realista.ambiente()
	root.add_child(w)
	root.add_child(Realista.sol())
	var chao := MeshInstance3D.new()
	chao.mesh = PlaneMesh.new()
	chao.mesh.size = Vector2(60, 60)
	chao.material_override = Realista._liso(Color(0.55, 0.52, 0.46), 0.9)
	root.add_child(chao)
	for i in tipos.size():
		for fase in 3:
			var t := Realista.torre(tipos[i], 1 if teresa else lado, Realista.DE_TERESA if teresa else arena)
			Realista.estragar(t, fase)
			t.position = Vector3((fase - 1) * 5.2, 0, 0 if i == 1 or teresa else 7.0)
			root.add_child(t)
	var c := Camera3D.new()
	root.add_child(c)
	c.fov = 30
	c.look_at_from_position(Vector3(0, 25, 15.5) if args.has("--jogo") else Vector3(0, 16, 23), Vector3(0, 0.4, 3.2))

func _process(_dt: float) -> bool:
	n += 1
	OS.delay_msec(400 if n < 4 else 0)
	if n == 5:
		root.get_texture().get_image().save_png("%s/estragos_%d_%d.png" % [pasta, arena, lado])
	return n == 5
