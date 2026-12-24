class_name Tropa
extends RefCounted
## Uma tropa ou torre em campo.

var id := 0
var tipo := ""
var d: Dictionary:
	set(valor):  # o raio e o voo são lidos milhares de vezes por segundo: ficam à mão
		d = valor
		raio = valor.raio
		_voa = valor.get("voa", false)
var raio := 0.0
var _voa := false
var lado := 0
var pos := Vector2.ZERO
var antes := Vector2.ZERO
var vida := 0.0
var espera := 0.3   # tempo até ao próximo golpe
var chegada := 0.0  # tempo até entrar em jogo
var procura := 0.0
var balanco := 0.0
var golpe := 0.0    # animação do golpe
var dor := 0.0      # clarão ao sofrer dano
var anda := false
var pose := INF         # rumo fixo, só para a montra do menu
var torre := false     # conta para a vitória
var edificio := false  # não se mexe: torres e caravelas
var lento := 0.0
var pressa := 0.0
var renasceu := false
var a_renascer := false
var alvo: Tropa = null

func magoar(quanto: float) -> void:
	if a_renascer:
		return
	vida -= quanto
	dor = 0.15

func voa() -> bool:
	return _voa
