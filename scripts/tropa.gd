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
var rumo := Vector2.ZERO  # para onde vai, quando anda
var rodeia: Tropa = null  # edifício a que dá a volta, por haver outro encostado
var rodeio := 0.0    # segundos que ainda vai a dar essa volta
var sentido := 1.0   # por que lado a dá
var pose := INF         # rumo fixo, só para a montra do menu
var torre := false     # conta para a vitória
var estrago := 0       # fase() mais alta por que a torre já passou
var edificio := false  # não se mexe: torres e caravelas
var lento := 0.0
var pressa := 0.0
var queima := 0.0   # ainda está no molho a ferver
var nevoa := 0.0    # sumida: ninguém a vê nem lhe acerta
var salto := 0.0    # tempo até poder sumir ou fazer o manguito outra vez
var presa: Tropa = null  # atrás de quem vai reaparecer
var gesto := 0.0    # está a fazer o manguito, parado
var provocado := 0.0  # só quer saber de quem lhe fez o manguito
var provocador: Tropa = null
var preso := 0.0    # agarrado por um Forcado: não anda nem bate
var preso_por: Tropa = null
var segura: Tropa = null  # quem ele está a agarrar
var grupo := {}     # partilhado por quem entrou na mesma carta
var arpoa := 0.0    # há quanto tempo lançou o arpão; zero se não o está a usar
var fisga: Tropa = null  # quem o arpão vai buscar
var salta_de := Vector2.INF  # sardinha acabada de saltar da canastra: de onde vem
var puxado := false  # vem pela corda do Baleeiro: não anda nem bate
var cais := Vector2.ZERO  # onde a corda o larga
var renasceu := false
var a_renascer := false
var alvo: Tropa = null

func magoar(quanto: float) -> void:
	if a_renascer or nevoa > 0:
		return
	vida -= quanto
	dor = 0.15

## Quanto mais depressa ou devagar age, com a pressa do Mister ou o canto da Fadista.
func ritmo() -> float:
	return (0.6 if lento > 0 else 1.0) * (1.35 if pressa > 0 else 1.0)

## O mesmo para as pernas, que também contam com o balanço do Craque.
func passada() -> float:
	return ritmo() * (1.0 + balanco * 1.1)

## Quão estragada se vê uma torre: 0 inteira, 1 a meia vida, 2 perto do fim. Só muda o aspeto.
func fase() -> int:
	return 2 if vida <= d.vida * 0.25 else (1 if vida <= d.vida * 0.5 else 0)

func voa() -> bool:
	return _voa
