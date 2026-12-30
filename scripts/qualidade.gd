class_name Qualidade
extends Node
## Níveis gráficos. Mede as imagens por segundo durante a partida e baixa o peso sozinho se o computador não acompanhar.

const NOMES := ["leves", "equilibrados", "máximos"]
const ESCALAS := [1.0, 1.0, 0.85, 0.7]  # o primeiro degrau tira só a suavização extra dos contornos
const AFINACAO := 2  # muda quando os níveis mudam, para não herdar uma descida feita com valores antigos
const RELATORIO := "user://desempenho.txt"

signal baixou

var nivel := 1
var passo := 0            # posição em ESCALAS
var a_medir := false      # só durante a partida
var mostrar := true
var testar := false
var rotulo := Label.new()
var _cenario: Cenario
var _mundo: Environment
var _sol: DirectionalLight3D
var _nuvens: MeshInstance3D
var _soma := 0.0
var _conta := 0
var _lentas := 0
var _filtro := -1  # filtro das sombras em uso; -1 = ainda por escolher
var _todas := {"tempo": 0.0, "imagens": 0, "pior": 0.0, "paragens": 0}

func montar(cenario: Cenario) -> void:
	_cenario = cenario
	_mundo = cenario.mundo.environment
	_sol = cenario.sol
	_nuvens = cenario.vida.nuvens
	var o := ConfigFile.new()
	if not Preparacao.imediata:  # nos testes, sempre os valores de origem
		o.load(Sons.FICHEIRO)
	if RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU:
		nivel = 0
	nivel = clampi(int(o.get_value("graficos", "nivel", nivel)), 0, 2)
	passo = clampi(int(o.get_value("graficos", "passo", 0)), 0, ESCALAS.size() - 1)
	if int(o.get_value("graficos", "afinacao", 0)) != AFINACAO:
		passo = 0
		nivel = maxi(nivel, 0 if RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU else 1)
	mostrar = bool(o.get_value("graficos", "contador", true))
	if OS.get_cmdline_user_args().has("--maximos"):
		nivel = 2
	rotulo.position = Vector2(20, 62)
	rotulo.add_theme_font_size_override("font_size", 15)
	rotulo.add_theme_color_override("font_color", Desenho.VIDRADO)
	rotulo.add_theme_color_override("font_shadow_color", Desenho.FUNDO)
	rotulo.visible = mostrar
	get_window().size_changed.connect(_escala)
	aplicar()

func escolher(qual: int) -> void:
	nivel = qual
	passo = 0
	_limpar_medida()
	aplicar()
	guardar()

func por_contador(sim: bool) -> void:
	mostrar = sim
	rotulo.visible = sim
	guardar()

func guardar() -> void:
	if Preparacao.imediata:
		return
	var o := ConfigFile.new()
	o.load(Sons.FICHEIRO)
	o.set_value("graficos", "nivel", nivel)
	o.set_value("graficos", "passo", passo)
	o.set_value("graficos", "afinacao", AFINACAO)
	o.set_value("graficos", "contador", mostrar)
	o.save(Sons.FICHEIRO)

func aplicar() -> void:
	var alto := nivel == 2
	_mundo.sdfgi_enabled = alto
	_mundo.ssil_enabled = alto
	_mundo.ssr_enabled = alto
	_mundo.glow_enabled = alto
	_mundo.ssao_enabled = alto
	# o ricochete tapa parte do céu; sem ele, a luz do céu tem de ser mais fraca para as sombras se verem
	_mundo.ambient_light_sky_contribution = 1.0 if alto else 0.15
	_mundo.ambient_light_color = Color("8fa6c8")
	_cenario.luz_do_ceu = 0.7 if alto else 0.38
	_sol.light_angular_distance = 0.6 if alto else 0.0
	_sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if alto else DirectionalLight3D.SHADOW_ORTHOGONAL
	_sombras()
	_nuvens.visible = nivel > 0
	_contornos()
	_escala()

## Mexer no filtro das sombras, mesmo com o valor igual, obriga o motor a preparar outra vez todos os materiais, e o jogo pára.
## Por isso só muda quando é mesmo diferente, e nunca a meio de uma partida: fica para o fim dela.
func _sombras() -> void:
	RenderingServer.directional_shadow_atlas_set_size(2048 if nivel == 0 else 4096, true)
	var filtro := RenderingServer.SHADOW_QUALITY_SOFT_LOW if nivel == 0 else RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	if filtro != _filtro and not a_medir:
		_filtro = filtro
		RenderingServer.directional_soft_shadow_filter_set_quality(filtro)

## Contornos: várias amostras por píxel e, nos níveis de cima, SMAA. O primeiro degrau tira o SMAA.
func _contornos() -> void:
	var v := get_viewport()
	var cheio := passo == 0
	v.msaa_3d = [Viewport.MSAA_2X if cheio else Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][nivel]
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if cheio and nivel > 0 else (Viewport.SCREEN_SPACE_AA_FXAA if v.msaa_3d == Viewport.MSAA_DISABLED else Viewport.SCREEN_SPACE_AA_DISABLED)

## Acima do limite de linhas o 3D é desenhado mais pequeno e ampliado. Os menus e as letras ficam sempre nítidos.
func _escala() -> void:
	var v := get_viewport()
	var linhas := maxf(1.0, get_window().size.y)
	var limite := 1080.0 if nivel == 0 else 1440.0
	v.scaling_3d_scale = clampf(minf(1.0, limite / linhas) * ESCALAS[passo], 0.4, 1.0)
	v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if v.scaling_3d_scale < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR
	v.fsr_sharpness = 0.6  # o valor de origem aguça demais e volta a mostrar os degraus

func _limpar_medida() -> void:
	_soma = 0.0
	_conta = 0
	_lentas = 0

func alvo() -> float:
	var hz := DisplayServer.screen_get_refresh_rate()
	return minf(60.0, hz if hz > 20 else 60.0) * 0.9

func _process(dt: float) -> void:
	if mostrar:
		rotulo.text = "%d imagens/s" % roundi(Engine.get_frames_per_second())
	if not a_medir or Preparacao.imediata and not testar:
		_limpar_medida()
		return
	_todas.tempo += dt
	_todas.imagens += 1
	_todas.pior = maxf(_todas.pior, dt)
	if dt > 0.05:
		_todas.paragens += 1
	_soma += dt
	_conta += 1
	if _soma >= 1.5:
		_lentas = _lentas + 1 if _conta / _soma < alvo() else 0
		_soma = 0.0
		_conta = 0
		if _lentas >= 2:
			_lentas = 0
			baixar()

## Desce um degrau: primeiro a resolução do 3D, depois o nível.
func baixar() -> bool:
	if passo < ESCALAS.size() - 1:
		passo += 1
	elif nivel > 0:
		nivel -= 1
		passo = 2
	else:
		return false
	aplicar()
	guardar()
	baixou.emit()
	return true

## Com outra janela à frente o jogo está em pausa: 30 imagens por segundo chegam e o portátil aquece menos.
func _notification(que: int) -> void:
	if Preparacao.imediata:
		return
	if que == NOTIFICATION_APPLICATION_FOCUS_OUT:
		Engine.max_fps = 30
	elif que == NOTIFICATION_APPLICATION_FOCUS_IN:
		Engine.max_fps = 0

func placa() -> String:
	return RenderingServer.get_video_adapter_name()

## Escreve um resumo da partida, para se perceber o que se passou neste computador.
func relatar() -> void:
	a_medir = false
	_sombras()
	if _todas.imagens < 30:
		return
	var f := FileAccess.open(RELATORIO, FileAccess.WRITE)
	if f != null:
		f.store_string("placa: %s (tipo %d)\njanela: %s a %.0f Hz\ngráficos: %s, escala %.2f\nmédia: %.0f imagens/s\npior imagem: %.0f ms\nparagens acima de 50 ms: %d em %.0f s\nversão: %s\n" % [
			placa(), RenderingServer.get_video_adapter_type(), get_window().size, DisplayServer.screen_get_refresh_rate(), NOMES[nivel], get_viewport().scaling_3d_scale,
			_todas.imagens / _todas.tempo, _todas.pior * 1000, _todas.paragens, _todas.tempo, ProjectSettings.get_setting("application/config/version")])
	_todas = {"tempo": 0.0, "imagens": 0, "pior": 0.0, "paragens": 0}
