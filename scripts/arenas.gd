class_name Arenas
## O que muda de uma arena para a outra. As regras são sempre as mesmas: isto é só aspeto.
## Para juntar uma: um modelo com a peça "fixo" (e "longe", se houver coisas que só os menus veem), uma linha aqui e o material do chão em realista.gd.
##
## gaivotas: se as há, no ar e nos sons.
## camara e olhar: de onde se vê a arena por trás dos menus.
## barcos: peça, sítio (x, z), rumo em graus e tamanho.
## obstaculos: x, z e raio do que a espuma contorna: rochas, estacas e barcos (no máximo 12, como em agua.gdshader).
## torres: número da arena cujo modelo tem as torres e as ruínas que se usam aqui. cacos: cores do que salta quando uma cai (a seguir vem a da equipa).
## margens: retângulos de terra (x e z mínimos, x e z máximos) a que a água encosta (no máximo 6).

const DADOS := [
	{
		"nome": "O Cais", "torres": 0, "cacos": [Color("b9b1a0"), Color("8f8676")], "gaivotas": true, "modelo": "arena.glb", "camara": Vector3(18.4, 7.2, 21.5), "olhar": Vector3(18.4, 1.9, 8.0), "sol": Color("ffe3bd"), "forca": 2.4,
		"barcos": [["barco_0", -0.1, 17.2, 24.0, 1.0], ["barco_1", 32.6, 16.9, 156.0, 1.0],
			["veleiro_0", -2.0, 1.75, 8.0, 0.66], ["veleiro_1", 34.0, 1.75, 172.0, 0.66],
			["veleiro_0", 16.2, -24.0, 200.0, 1.0]],  # o último é só para o menu
		"obstaculos": [Vector3(-1.2, 11.4, 0.85), Vector3(33.3, 11.4, 0.85), Vector3(-1.8, 8.6, 0.6), Vector3(33.8, 8.6, 0.6),
			Vector3(3.6, 15.7, 0.8), Vector3(29.5, 15.6, 0.8), Vector3(-2.75, 3.5, 0.35), Vector3(34.75, 3.5, 0.35),
			Vector3(-0.1, 17.2, 0.9), Vector3(32.6, 16.9, 0.9), Vector3(-2.0, 1.75, 0.55), Vector3(34.0, 1.75, 0.55)],
		"margens": [Vector4(-9.0, -14.0, 14.1, -0.8), Vector4(17.9, -14.0, 41.0, -0.8)],
		"agua": {},
	},
	{
		"nome": "O Douro", "torres": 1, "cacos": [Color("8a5a2e"), Color("5a1020")], "gaivotas": false, "longe": true, "modelo": "arena_douro.glb", "camara": Vector3(18.4, 7.4, 24.0), "olhar": Vector3(18.4, 3.0, 9.0), "sol": Color("ffd6a0"), "forca": 2.55,
		"barcos": [["rabelo_0", -1.78, 7.2, 87.0, 0.92], ["rabelo_1", 33.78, 7.2, 93.0, 0.92], ["rabelo_1", 15.6, -20.0, 250.0, 1.0]],
		"obstaculos": [Vector3(-2.0, 13.2, 0.7), Vector3(34.0, 13.2, 0.7), Vector3(-1.78, 7.2, 0.7), Vector3(33.78, 7.2, 0.7), Vector3(-1.78, 9.0, 0.5), Vector3(33.78, 9.0, 0.5), Vector3(-1.78, 5.4, 0.5), Vector3(33.78, 5.4, 0.5)],
		"margens": [Vector4(-30.0, -46.0, 14.1, -0.8), Vector4(17.9, -46.0, 62.0, -0.8), Vector4(-7.0, 16.5, 2.7, 24.0), Vector4(29.3, 16.5, 39.0, 24.0)],
		# rio fundo e verde, com pouca vaga
		"agua": {"mar_raso": Vector3(0.022, 0.100, 0.080), "mar_fundo": Vector3(0.008, 0.055, 0.062), "leito": Vector3(0.50, 0.44, 0.30),
			"passagem": Vector3(1.25, 0.62, 0.85), "vagas": 0.45, "espumar": 0.55},
	},
]

static func agua(qual: int) -> Dictionary:
	var d: Dictionary = DADOS[qual]
	var v: Dictionary = d.agua.duplicate()
	var longe := Vector3(9999, 9999, 0)
	var o := PackedVector3Array(d.obstaculos)
	while o.size() < 12:
		o.append(longe)
	var m := PackedVector4Array(d.margens)
	while m.size() < 6:
		m.append(Vector4(9999, 9999, 9999, 9999))
	v.obstaculos = o
	v.margens = m
	return v
