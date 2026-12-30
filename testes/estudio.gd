extends SceneTree
## Fotografa uma carta no estúdio, para as imagens das cartas e para rever as figuras.
## godot --path . -s res://testes/estudio.gd -- <carta> <corpo|cara|costas|leve|carta> <ficheiro.png> [animação] [segundo] [lado]
const PLANOS := {  # de onde, para onde, abertura
	"corpo": [Vector3(1.35, 1.35, 4.2), Vector3(0, 0.92, 0), 26.0], "leve": [Vector3(1.35, 1.35, 4.2), Vector3(0, 0.92, 0), 26.0],
	"costas": [Vector3(-1.6, 1.6, -4.0), Vector3(0, 0.92, 0), 26.0], "cara": [Vector3(0.42, 1.72, 1.45), Vector3(0, 1.60, 0.02), 24.0],
	"lado": [Vector3(4.4, 1.5, 0.3), Vector3(0, 0.92, 0), 26.0], "cima": [Vector3(3.0, 7.6, 3.2), Vector3(0, 0.8, 0), 16.0]}
const LUPA := {"sardinhas": 0.3, "pastel": 0.42, "galo": 0.72, "eletrico": 1.6, "caravela": 1.1}  # as mais pequenas veem-se de mais perto
var a := OS.get_cmdline_user_args()
var n := 0

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.msaa_3d = Viewport.MSAA_4X
	var amb := WorldEnvironment.new()
	var e := Realista.ambiente()
	amb.environment = e
	root.add_child(amb)
	var sol := Realista.sol()
	sol.directional_shadow_max_distance = 14
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	root.add_child(sol)
	var f := Realista.figura(a[0], int(a[5]) if a.size() > 5 else 0, a[1] not in ["leve", "cima"])
	f.scale = Vector3.ONE
	root.add_child(f)
	var b: Node3D = f.get_node_or_null("Bola")
	if b != null:
		b.position = Vector3(0.36, 0.112, 0.34) if a[1] != "carta" else Vector3(-0.1, 0.112, 0.6)
	if f.has_meta("anim"):
		var ap: AnimationPlayer = f.get_meta("anim")
		ap.play(a[3] if a.size() > 3 else "parado")
		ap.seek(float(a[4]) if a.size() > 4 else 0.0, true)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.near = 0.02
	if a[1] == "carta":
		var r: Array = Gente.posar(a[0], f)
		cam.fov = r[2]
		cam.look_at_from_position(r[0], r[1])
		root.transparent_bg = true
		e.background_mode = Environment.BG_CLEAR_COLOR
		e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY  # sem isto, com o fundo transparente, o metal fica preto
		var luz := OmniLight3D.new()  # contraluz, para a figura se separar do fundo
		luz.position = Vector3(-1.8, 2.6, -1.6)
		luz.light_energy = 2.5
		root.add_child(luz)
	else:
		var p: Array = PLANOS[a[1]]
		cam.fov = p[2]
		var k: float = LUPA.get(a[0], 1.0)
		cam.look_at_from_position(p[0] * k, p[1] * (k if a[1] != "cara" else 1.0))
		var chao := MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2(30, 30)
		chao.mesh = q
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.55, 0.52, 0.47)
		chao.material_override = m
		root.add_child(chao)
	var t := 0
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			t += (m.mesh.surface_get_array_index_len(i) if m.mesh is ArrayMesh else 0) / 3
	print("triângulos: ", t)

func _process(_d: float) -> bool:
	n += 1
	if n < 4:
		return false
	root.get_texture().get_image().save_png(a[2])
	return true
