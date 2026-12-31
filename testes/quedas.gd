extends SceneTree
## Quedas passo a passo, uma figura por linha, para rever que ninguém entra no chão nem fica de braços no ar.
## godot --path . --resolution 1600x900 -s res://testes/quedas.gd -- <ficheiro.png> [cartas, separadas por vírgulas] [rotação] [lado] [animação] [altura da câmara]
const PASSOS := [0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.1]
const TODAS := "craque,viriato,padeira,sebastiao,mister,caretos,fadista,adamastor,zepovinho,forcados,varina,baleeiro,galo,sardinhas,caravela,queijo"
const LARGO := 2.6
const FUNDO := 2.6
var a := OS.get_cmdline_user_args()
var n := 0

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.msaa_3d = Viewport.MSAA_4X
	var amb := WorldEnvironment.new()
	amb.environment = Realista.ambiente()
	amb.environment.background_mode = Environment.BG_COLOR
	amb.environment.background_color = Color("cfe3e0")
	root.add_child(amb)
	var sol := Realista.sol()
	sol.directional_shadow_max_distance = 60
	root.add_child(sol)
	var cartas := (a[1] if a.size() > 1 and a[1] else TODAS).split(",")
	var qual: String = a[4] if a.size() > 4 else "cair"
	for i in cartas.size():
		for k in PASSOS.size():
			var f := Realista.figura(cartas[i], int(a[3]) if a.size() > 3 else 0)
			f.scale = Vector3.ONE * (1.0 if cartas[i] != "caravela" else 0.8)
			f.rotation_degrees.y = float(a[2]) if a.size() > 2 else 90.0
			f.position = Vector3((k - PASSOS.size() / 2.0 + 0.5) * LARGO, 0, i * FUNDO)
			root.add_child(f)
			var ap: AnimationPlayer = f.get_meta("anim")
			ap.play(qual)
			ap.seek(minf(PASSOS[k], ap.current_animation_length), true)
	var chao := MeshInstance3D.new()
	chao.mesh = PlaneMesh.new()
	chao.mesh.size = Vector2(80, 80)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.55, 0.52, 0.47)
	chao.material_override = m
	root.add_child(chao)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.size = LARGO * PASSOS.size()
	var graus := deg_to_rad(float(a[5]) if a.size() > 5 else 28.0)
	var meio := Vector3(0, 0.6, (cartas.size() - 1) * FUNDO / 2.0)
	cam.look_at_from_position(meio + Vector3(0, sin(graus), cos(graus)) * 40, meio)

func _process(_d: float) -> bool:
	n += 1
	if n < 4:
		return false
	root.get_texture().get_image().save_png(a[0])
	return true
