class_name Folha
extends Node2D
## Parte do ecrã que só se volta a desenhar quando muda o que mostra.
## O motor guarda o desenho de cada nó, por isso uma folha parada não custa nada.

var _pintar: Callable  # recebe a folha onde desenhar
var _chave: Variant = null

func _init(pintar: Callable) -> void:
	_pintar = pintar

## "chave" tem tudo aquilo de que o desenho depende.
func mostrar(chave: Array) -> void:
	show()
	if chave != _chave:
		_chave = chave
		queue_redraw()

func _draw() -> void:
	if _chave != null:
		_pintar.call(self)
