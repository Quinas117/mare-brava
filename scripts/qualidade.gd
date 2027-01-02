class_name Qualidade
extends Node
## Níveis gráficos. Mede as imagens por segundo durante a partida e baixa o peso sozinho se o computador não acompanhar.

const NOMES := ["leves", "equilibrados", "máximos"]
const ESCALAS := [1.0, 1.0, 0.85, 0.7]  # o primeiro degrau tira só a suavização extra dos contornos
const AFINACAO := 2  # muda quando os níveis mudam, para não herdar uma descida feita com valores antigos
const RELATORIO := "user://desempenho.txt"
const AMOSTRAS := "rendering/anti_aliasing/quality/msaa_3d"  # para que contornos a placa prepara os materiais por trás, sem parar o jogo
const PARTIDAS := 2     # partidas seguidas sem descidas até voltar a experimentar um degrau acima
const PARTIDAS_MAX := 16

static var atual: Qualidade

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
var castelo: Environment    # o ar do menu inicial
var _soma := 0.0
var _conta := 0
var _lentas := 0
var _escolhido := 1        # nível pedido nas opções; o que está em uso pode ser mais baixo, se o jogo desceu sozinho
var _boas := 0             # partidas seguidas sem descer
var _paciencia := PARTIDAS
var _desceu := false       # nesta partida
var _subiu := false        # antes desta partida, à experiência
var _maximos_prontos := false
var _pedido := 0
var poupar_menu := false    # desde que a cortina abre
var _todas := {"tempo": 0.0, "imagens": 0, "pior": 0.0, "paragens": 0}

func montar(cenario: Cenario) -> void:
	atual = self
	_cenario = cenario
	_mundo = cenario.ar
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
	_escolhido = clampi(int(o.get_value("graficos", "escolhido", nivel)), nivel, 2)
	_boas = int(o.get_value("graficos", "boas", 0))
	_paciencia = clampi(int(o.get_value("graficos", "paciencia", PARTIDAS)), PARTIDAS, PARTIDAS_MAX)
	mostrar = bool(o.get_value("graficos", "contador", true))
	if OS.get_cmdline_user_args().has("--maximos"):
		nivel = 2
		_escolhido = 2
	# Mudar este filtro deita fora tudo o que a placa já preparou, e o jogo pára segundos. Escolhe-se aqui e não muda até fechar.
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW if nivel == 0 else RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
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
	_escolhido = qual
	_boas = 0
	_paciencia = PARTIDAS
	_subiu = false
	_limpar_medida()
	guardar()
	_mudar()

## Aplica o nível, mas só depois de a placa ter tudo pronto para ele. Entretanto o jogo segue com o anterior.
func _mudar() -> void:
	_pedido += 1
	var pedido := _pedido
	if pode_preparar():
		if nivel == 2 and not _maximos_prontos:
			await preparar_maximos()
		else:
			await preparar_contornos(nivel, passo)
		await sossego(get_tree())
		if pedido != _pedido:
			return
	aplicar()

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
	o.set_value("graficos", "escolhido", _escolhido)
	o.set_value("graficos", "boas", _boas)
	o.set_value("graficos", "paciencia", _paciencia)
	o.set_value("graficos", "afinacao", AFINACAO)
	o.set_value("graficos", "contador", mostrar)
	o.save(Sons.FICHEIRO)

func aplicar() -> void:
	var alto := nivel == 2
	_maximos_prontos = _maximos_prontos or alto
	_mundo.sdfgi_enabled = alto
	_reflexos()
	_mundo.glow_enabled = alto
	_mundo.ssao_enabled = alto
	# o ricochete tapa parte do céu; sem ele, a luz do céu tem de ser mais fraca para as sombras se verem
	_mundo.ambient_light_sky_contribution = 1.0 if alto else 0.15
	_mundo.ambient_light_color = Color("8fa6c8")
	_cenario.luz_do_ceu = 0.7 if alto else 0.38
	_sol.light_angular_distance = 0.6 if alto else 0.0
	_sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if alto else DirectionalLight3D.SHADOW_ORTHOGONAL
	RenderingServer.directional_shadow_atlas_set_size(2048 if nivel == 0 else 4096, true)
	_nuvens.visible = nivel > 0
	if castelo != null:
		castelo.ssao_enabled = alto
		castelo.glow_enabled = nivel > 0  # o halo das velas
	_contornos()
	_escala()

## Os reflexos e o ricochete miúdo não se notam atrás dos menus, com as figuras ao perto a encher o ecrã, e pesam uns 20 %.
func _reflexos() -> void:
	var sim := nivel == 2 and not (poupar_menu and _cenario._vista_alvo > 0.5 and _cenario.plano.is_empty())
	if _mundo.ssr_enabled != sim or _mundo.ssil_enabled != sim:
		_mundo.ssil_enabled = sim
		_mundo.ssr_enabled = sim

static func _amostras(n: int, p: int) -> Viewport.MSAA:
	return [Viewport.MSAA_2X if p == 0 else Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][n]

## Contornos: várias amostras por píxel e, nos níveis de cima, SMAA. O primeiro degrau tira o SMAA.
func _contornos() -> void:
	var v := get_viewport()
	var cheio := passo == 0
	v.msaa_3d = _amostras(nivel, passo)
	_pedir_amostras(v.msaa_3d)
	v.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if cheio and nivel > 0 else (Viewport.SCREEN_SPACE_AA_FXAA if v.msaa_3d == Viewport.MSAA_DISABLED else Viewport.SCREEN_SPACE_AA_DISABLED)

# --- preparar a placa -------------------------------------------------------
# Cada material tem de ser preparado para cada quantidade de amostras dos contornos. O motor fá-lo por trás, mas só para a
# quantidade escrita em AMOSTRAS; para as outras, só quando já precisa delas, e o jogo pára. Por isso pedimos-lhas antes.

static func pode_preparar() -> bool:
	return RenderingServer.get_current_rendering_method() == "forward_plus"

static func _pedir_amostras(quantas: int) -> void:
	if ProjectSettings.get_setting(AMOSTRAS) != quantas:
		ProjectSettings.set_setting(AMOSTRAS, quantas)

## Espera que a placa acabe o que já lhe foi pedido, sem parar o jogo: uma tarefa posta no fim da fila só corre depois das outras.
static func sossego(arvore: SceneTree) -> void:
	await arvore.process_frame
	await arvore.process_frame
	var fim := WorkerThreadPool.add_task(func() -> void: pass, true)
	while not WorkerThreadPool.is_task_completed(fim):
		await arvore.process_frame
	WorkerThreadPool.wait_for_task_completion(fim)
	await arvore.process_frame

## Pede, por trás, tudo o que há em cena para os contornos de um nível. Só se faz quando ele vem a caminho: cada um ocupa memória.
func preparar_contornos(n: int, p: int) -> void:
	if not pode_preparar() or _amostras(n, p) == get_viewport().msaa_3d:
		return
	_pedir_amostras(_amostras(n, p))
	await get_tree().process_frame
	await get_tree().process_frame
	_pedir_amostras(get_viewport().msaa_3d)

## O degrau a seguir ao que está em uso: [nível, passo], ou vazio se já está no fundo.
func _degrau() -> Array:
	if passo < ESCALAS.size() - 1:
		return [nivel, passo + 1]
	return [nivel - 1, 2] if nivel > 0 else []

func preparar_degrau() -> void:
	var d := _degrau()
	if not d.is_empty():
		await preparar_contornos(d[0], d[1])

## O mesmo para os gráficos máximos, que além dos contornos têm luz que ricocheteia e reflexos.
## Uma cena mínima, fora do ecrã, liga isso tudo: basta para o motor preparar os materiais do jogo inteiro.
func preparar_maximos() -> void:
	var e := estufa(true)
	add_child(e)
	_pedir_amostras(Viewport.MSAA_4X)
	for i in 3:
		await get_tree().process_frame
	e.queue_free()
	_pedir_amostras(get_viewport().msaa_3d)

## Mostra um nível sem o escolher nem guardar. Só para a primeira abertura; no fim, aplicar().
func experimentar(n: int, p: int) -> void:
	var antes := [nivel, passo]
	nivel = n
	passo = p
	aplicar()
	nivel = antes[0]
	passo = antes[1]

## Uma cena mínima, fora do ecrã, com as mesmas luzes do nível em uso ou, se `tudo`, com as dos máximos.
func estufa(tudo := false) -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(64, 64)
	v.own_world_3d = true
	v.msaa_3d = Viewport.MSAA_4X if tudo else get_viewport().msaa_3d
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var ar := WorldEnvironment.new()
	ar.environment = _mundo.duplicate()
	if tudo:
		_maximos_prontos = true
		for k in ["sdfgi_enabled", "ssil_enabled", "ssr_enabled", "glow_enabled", "ssao_enabled"]:
			ar.environment.set(k, true)
	v.add_child(ar)
	var cubo := MeshInstance3D.new()
	cubo.mesh = BoxMesh.new()
	cubo.position.z = -3
	v.add_child(cubo)
	v.add_child(Camera3D.new())
	return v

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
	_reflexos()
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
		if _lentas == 1:  # se continuar assim desce daqui a segundo e meio: a placa que se vá preparando
			preparar_degrau()
		if _lentas >= 2:
			_lentas = 0
			baixar()

## Desce um degrau: primeiro a resolução do 3D, depois o nível.
func baixar() -> bool:
	var d := _degrau()
	if d.is_empty():
		return false
	nivel = d[0]
	passo = d[1]
	_desceu = true
	aplicar()
	guardar()
	baixou.emit()
	return true

## No fim de cada partida. Uma descida pode ter sido um mau momento do computador: ao fim de umas partidas sem descer, experimenta
## o degrau de cima. Se voltar a descer logo a seguir, espera o dobro das partidas até tentar outra vez.
func _repensar() -> void:
	if _desceu:
		if _subiu:
			_paciencia = mini(_paciencia * 2, PARTIDAS_MAX)
		_boas = 0
	elif nivel < _escolhido or passo > 0:
		_boas += 1
	_subiu = false
	_desceu = false
	if _boas >= _paciencia:
		_boas = 0
		_subiu = true
		if passo > 0:
			passo -= 1
		else:
			nivel += 1
		_mudar()
	guardar()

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
	if _todas.imagens < 30:
		return
	var f := FileAccess.open(RELATORIO, FileAccess.WRITE)
	if f != null:
		f.store_string("placa: %s (tipo %d)\njanela: %s a %.0f Hz\ngráficos: %s, escala %.2f\nmédia: %.0f imagens/s\npior imagem: %.0f ms\nparagens acima de 50 ms: %d em %.0f s\nversão: %s\n" % [
			placa(), RenderingServer.get_video_adapter_type(), get_window().size, DisplayServer.screen_get_refresh_rate(), NOMES[nivel], get_viewport().scaling_3d_scale,
			_todas.imagens / _todas.tempo, _todas.pior * 1000, _todas.paragens, _todas.tempo, ProjectSettings.get_setting("application/config/version")])
	if _todas.tempo > 45.0 or _desceu:  # uma partida deixada logo no início não diz nada
		_repensar()
	_todas = {"tempo": 0.0, "imagens": 0, "pior": 0.0, "paragens": 0}
