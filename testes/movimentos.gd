extends SceneTree
## Tira de imagens de uma animação, para rever os movimentos sem abrir o jogo.
## godot --path . --resolution 260x340 -s res://testes/movimentos.gd -- <carta> <animação> <ficheiro.png> [imagens] [rotação] [perto]
var a := OS.get_cmdline_user_args()
var n := 0
var quantas := 8
var ap: AnimationPlayer
var tira: Image

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	quantas = int(a[3]) if a.size() > 3 else 8
	var amb := WorldEnvironment.new()
	amb.environment = Realista.ambiente()
	amb.environment.background_mode = Environment.BG_COLOR
	amb.environment.background_color = Color("cfe3e0")
	root.add_child(amb)
	root.add_child(Realista.sol())
	var f := Realista.figura(a[0], 0, a.size() > 5)
	f.scale = Vector3.ONE
	f.rotation_degrees.y = float(a[4]) if a.size() > 4 else 35.0
	root.add_child(f)
	ap = f.get_meta("anim")
	ap.play(a[1])
	var chao := MeshInstance3D.new()
	chao.mesh = PlaneMesh.new()
	chao.mesh.size = Vector2(8, 8)
	root.add_child(chao)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = 27
	cam.look_at_from_position(Vector3(0, 1.6, 5.2), Vector3(0, 0.98, 0))
	_seguir(0)

func _seguir(i: int) -> void:
	ap.seek(ap.current_animation_length * i / quantas, true)

func _process(_d: float) -> bool:
	n += 1
	if n % 3 != 0:
		return false
	var i := n / 3 - 1
	var im := root.get_texture().get_image()
	if tira == null:
		tira = Image.create(im.get_width() * quantas, im.get_height(), false, im.get_format())
	tira.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(im.get_width() * i, 0))
	if i == quantas - 1:
		tira.save_png(a[2])
		return true
	_seguir(i + 1)
	return false
