# Maré Brava

Projeto em Godot 4.8. Abre o Godot, escolhe Importar e aponta para `project.godot`. F5 corre o jogo.

- `scripts/cartas.gd`: todos os números das cartas e das torres. É o melhor sítio para experimentar mudanças.
- `scripts/partida.gd`: regras. `scripts/adversario.gd`: o computador.
- `scripts/bonecos.gd`: formas simples para as balas e as notas de música. `cenario.gd` e `azulejos.gd`: arena, rio e casario. `arena.gd`: animações e efeitos (`enxame.gd` desenha de uma vez os cacos, o pó e o fumo). `barras.gd` e `mao.gd`: vida, cartas e energia (`folha.gd` é uma parte do ecrã que só se redesenha quando muda). `desenho.gd`: cores.
- `scripts/menus.gd`: todos os menus, o tema dos botões e a dificuldade guardada. `mare.gd` e `realista/mare.gdshader`: a água que lhes serve de fundo, mais agitada quanto mais difícil a partida.
- `scripts/festa.gd`: a festa entre o fim da partida e o ecrã do resultado (3,2 s a ganhar, 2 s a perder, nada no empate; um clique, o Espaço, o Enter ou o Esc saltam-na). Quem ganhou salta e levanta os braços, quem perdeu baixa a cabeça. Como festeja cada carta está em `MODOS`; uma carta nova que lá não esteja usa `COMUM`. Os movimentos são feitos por cima da animação `parado`, sem mexer nos modelos. Os papelinhos só aparecem quando o jogador ganha e são desenhados por `realista/papelinhos.gdshader`. `testes/festa.gd` confirma tudo sem ecrã e, com uma pasta, fotografa.
- `scripts/campanha.gd`: modo campanha. Desistir ou fechar a janela a meio conta como derrota. As taças por vitória, a que altura muda o bot, onde se ganha cada carta e onde se sobe de arena estão nas constantes do início. `testes/campanha.gd` confirma as contas, sem ecrã. O progresso guarda-se em `user://campanha.cfg`.
- `scripts/mapa.gd`: o mapa da campanha, que enche o ecrã em `Menus.campanha()` e no fim de cada partida da campanha, quando a caravela anda. Só desenha o que muda (caminho, recortes acesos ou apagados, caravela); com ele à vista o 3D pára. `testes/mapa.gd` confirma-o, sem ecrã, e com uma pasta no fim tira fotografias.
- `ferramentas/mapa/`: faz as imagens do mapa. Mudar as taças ou juntar uma carta em `scripts/campanha.gd` obriga a mudar `PASSOS` e `LUG` em `pintar.js` e a correr tudo outra vez. Numa pasta de trabalho à parte, por esta ordem: `geo.py` (alturas) e `geo.js` (costa e rios), `aguarela.py` (figuras pintadas em `pint/`, a partir das imagens das cartas e das torres), `pintar_tudo.js` (o papel e os recortes), `cozer.gd` (o papel na mesa, à luz das velas) e `juntar.py <pasta do jogo>`, que escreve `realista/mapa_fundo.webp`, `realista/mapa_recortes.webp` e `scripts/mapa_dados.gd`. O material de partida está guardado com a proposta, fora do repositório.
- `scripts/castelo.gd`: o menu inicial. D. Afonso Henriques e D. Teresa jogam xadrez à luz das velas e seis figuras do jogo são os botões. Só se desenha o castelo ou a arena, nunca os dois; a troca faz-se por trás da água (`principal.gd`). A sala, a mesa, as duas pessoas e os movimentos vêm de `realista/castelo/castelo.scn`, feito por `ferramentas/castelo/cozer.gd`. Para juntar ou mudar uma peça-botão: `Castelo.PECAS` e `Menus.inicial()`. Para o fotografar: `testes/castelo.gd`. Para o percorrer com rato e teclado: `testes/entrada.gd`.
- `scripts/arenas.gd`: o que distingue cada arena (modelo, torres, luz, água, barcos, neve, fumo, som e câmara dos menus). As regras são iguais em todas.
- `scripts/tarde.gd`: o pôr do sol do minuto e meio final, com as cores de cada arena e quanto demora a chegar. `Cenario._iluminar()` mistura-as com a luz de dia. `testes/tarde.gd` confirma, sem ecrã, que só aparece no prolongamento e que o dia volta igual; com ecrã, fotografa uma arena a várias horas.
- `scripts/escolha_baralho.gd`, `carta_menu.gd` e `baralhos.gd`: ver, trocar e guardar as cartas do baralho.
- `scripts/guiao.gd`: o que D. Afonso Henriques e D. Teresa dizem, e as cenas da apresentação e do fim da lição (câmara, figuras e falas). `filme.gd` mostra essas cenas.
- `scripts/licao.gd`: a lição a jogar. Decide que carta é a vez, quando o campo espera e a força das torres de D. Teresa; `balao.gd` desenha a fala em cima. `testes/licao.gd` joga-a inteira, sem ecrã, e `testes/filme.gd` fotografa tudo.
- A apresentação e a lição aparecem sozinhas uma vez. Para as ver como da primeira vez, apagar `apresentado` de `user://opcoes.cfg`.
- `scripts/ver_cartas.gd`: a página com o que cada carta faz.
- `testes/menus.gd`: confirma, sem ecrã, que os menus se percorrem com as setas e que o Esc volta atrás.
- `testes/regras.gd` e `testes/equilibrio.gd`: correm sem ecrã, com `godot --headless --path . -s res://testes/regras.gd`.
- `testes/adversario.gd`: também sem ecrã. Sozinho, confirma que nenhuma mão deixa o computador parado; com `-- bravo bravo 0 120`, mede que cartas joga, quanto tempo espera e quem ganha.
- `scripts/sons.gd`: música, mar e efeitos. Os ficheiros de `sons/` são feitos por `ferramentas/sons.py` a partir das gravações CC0 de `ferramentas/sons_fontes/`; as origens estão em `sons/LICENCAS.md`. `testes/sons.gd` confirma que existem todos e que tocam.
- `sons/falas/`: o que cada carta diz ao entrar em campo (`falar()` em `scripts/sons.gd`, com volume próprio nas opções). Se outra carta entrar entretanto, a que já falava baixa um pouco e volta a subir no fim. As vozes são inventadas por computador: `ferramentas/falas/gerar.py` grava-as e `acabar.py` dá-lhes altura, eco e volume, a partir de `tomadas/`.
- `testes/rasto.gd`: impressão digital de partidas inteiras, sem ecrã. Se mudares o código das regras sem querer mudar o jogo, os números têm de sair iguais aos de antes.
- `testes/desempenho.gd`: mede arranque, tempo por imagem e peças desenhadas numa partida sempre igual.

## Aspeto realista

- `scripts/realista.gd`: luz, materiais, arena, tamanho e animação das figuras.
- `scripts/gente.gd`: materiais de cada figura e a pose de cada imagem de carta. Os modelos estão em `realista/gente/`: `<carta>.glb` para as partidas e `<carta>_perto.glb`, muito mais detalhado, para o menu e as imagens.
- `ferramentas/gente/`: um script de Blender por carta. `gente.py` e `movimentos.py` servem as pessoas; o Adamastor é feito de blocos de rocha em `adamastor.py`; `coisas.py` serve o Galo, as Sardinhas, o Elétrico, a Caravela, o Pastel e a Francesinha. Depois de gerar, copiar o resultado para `realista/gente/`, correr `importar.py` e importar no Godot.
- `ferramentas/gente/andar.py <carta>`: refaz a animação `correr` com os pés presos ao chão, à velocidade da carta em `scripts/cartas.gd`, e troca-a dentro dos dois modelos. Correr outra vez se a velocidade mudar ou se a figura for gerada de novo. No jogo, `Tropa.passada()` acelera ou abranda as pernas.
- `ferramentas/gente/golpes.py <carta>`: refaz `atacar` com o peso do corpo e junta `aterrar`, nos dois modelos. Ao refazer uma figura, corre primeiro o script dela, depois `andar.py` e por fim este; antes destes dois, apaga `dados/corrida_<carta>.glb` e `dados/golpe_<carta>.glb`, para partirem da figura nova.
- `ferramentas/gente/quedas.py [carta ...]`: refaz `cair` só nos modelos das partidas, com numpy e sem Blender (uns 10 s para todas). Mede os vértices em cada imagem para nada entrar no chão, pousa os braços e larga ao lado o que a figura leva; o sítio onde cada peça cai está em `PECAS`. Correr no fim, depois de `andar.py` e `golpes.py`, sempre que uma figura for gerada de novo. `glb.py` tem as funções que trocam animações dentro de um `.glb`.
- `ferramentas/gente/maos.py`: mãos que agarram. Os dedos fecham até tocarem no cabo, seguram uma placa pela beira ou ficam descontraídos; `fecho()` entra no lugar de `fecha` em `Movimentos`.
- `ferramentas/gente/aliviar.gd`: corre sozinho ao importar os modelos das partidas. Faz versões mais simples para ver ao longe, tira pestanas, deixa metade dos fios (mais largos) e junta a malha `sombra`. Se for alterado, apagar esses modelos de `.godot/imported/` e importar outra vez.
- Nas partidas não usar `pele.gdshader`: um só material com SSS_STRENGTH, mesmo a zero, liga passagens a mais no ecrã inteiro. Usar `pele_leve.gdshader`.
- `ferramentas/gente/aro.py`: o aro de D. Afonso Henriques, à medida do cabelo. Corre depois de `afonso.py`, sobre os dois modelos já em `realista/gente/`. A seguir, refazer `castelo.scn`.
- `ferramentas/gente/aliviar_perto.gd`: o mesmo para os modelos `_perto`. Junta-lhes versões mais simples, que o motor usa sozinho quando a figura aparece pequena (no menu); de perto vê-se o modelo inteiro. Assim o menu desenha metade dos triângulos. Um `_perto.glb` novo tem de ter este ficheiro em `import_script/path`; `importar.py` trata disso.
- `ferramentas/gente/povo.py`: peças do Zé Povinho e dos Forcados (barriga, cinta, colete, chapéu) e `Maos`, que prende as mãos a um sítio do corpo durante uma animação. Estas duas figuras têm uma animação a mais: `manguito` e `pega`. A Varina e o Baleeiro usam as mesmas peças.
- `ferramentas/gente/varina.py` e `baleeiro.py`: a canastra e o arpão têm um osso próprio (`canastra`, `arpao`), para caírem ao chão quando a figura cai. A animação `arpao` larga o arpão aos 0,26 s (`LARGA`, em `scripts/realista.gd`) e acerta aos 0,4 s (`LANCO`, em `scripts/partida.gd`); daí em diante quem o desenha no ar, com a corda, é `_mostrar_cordas()` em `scripts/arena.gd`.
- `ferramentas/gente/queijo.py`: o Queijo da Serra. A animação `correr` dá uma volta inteira ao ritmo de `rapidez`, em `scripts/cartas.gd`; se ela mudar, gerar outra vez.
- `ferramentas/gente/afonso.py` e `teresa.py`: as duas figuras da lição. O castelo dela é `realista/castelo_teresa.glb`, feito por `ferramentas/figuras/castelo_teresa.py`.
- `testes/movimentos.gd`: tira de imagens de uma animação, para rever os movimentos.
- `testes/reacao.gd`: confirma, sem ecrã, a aterragem e a reação à pancada de todas as tropas, e que cada uma volta exatamente ao sítio. Confirma também as quedas: ninguém abaixo do chão, braços pousados e peças de volta à mão quando a figura é usada outra vez.
- `testes/quedas.gd`: fotografa as quedas passo a passo, uma carta por linha.
- `testes/estudio.gd`: fotografa uma carta no estúdio; é assim que se fazem as imagens `carta_<carta>.png`, guardadas em `ferramentas/cartas/figuras/` (tropas) e `realista/` (feitiços).
- `ferramentas/cartas/`: as cartas de azulejo dos feitiços (`realista/azulejo_<carta>.png`), em dois formatos: menus e mão (`_mao`). Refazem-se com `node ferramentas/cartas/gerar.js`, que parte das imagens `realista/carta_<carta>.png`. O nome e o custo são escritos pelo jogo. Os cenários das tropas são feitos no Blender com `cenarios.py`, uma função por carta; `juntar.py` põe-lhes a figura à frente e grava `realista/janela_<carta>.png` (menus), `janela_<carta>_mao.png` (mão) e `vista_<carta>.webp` (quadro grande do baralho). Uma tropa nova precisa de uma função em `cenarios.py` e de uma linha em `FIG`, no `juntar.py`.
- `realista/po.gdshader`: pó, fumo, espuma e rasto, desenhados de uma vez por `enxame.gd`. Uma cor com transparência sai esbatida; uma cor opaca sai nítida.
- `realista/poca.gdshader` e `realista/nevoa.gdshader`: o molho da Francesinha e o queijo derretido no chão, e o nevoeiro e o vapor.
- `scripts/vida.gd`: o que mexe à volta da arena (barcos, gaivotas, peixes e sombras de nuvens). O mar está em `realista/agua.gdshader` e o vento em `realista/vento.gdshader`.
- `realista/`: modelos, texturas, sombreadores e imagens das cartas. As licenças estão em `realista/LICENCAS.md`.
- `ferramentas/figuras/`: funções de base usadas por `ferramentas/gente/` e a arena; `arena_jogo.py` faz a arena do cais e `arena_douro.py` a do Douro, com as mesmas peças e as torres de `torres_douro.py`; `chao_pintado.py` e `chao_douro.py` pintam o chão de cada uma. `arenas_3_4.py` faz a Serra e o Vulcão, com as torres e o cenário de `cena_serra.py` e `cena_vulcao.py`, e `chao_3_4.py` pinta os dois chãos. As rachas de lava do Vulcão seguem as juntas da calçada (`rachas()` em `cena_vulcao.py`): se mudares o tamanho das pedras em `chao_3_4.py`, muda-o também em `juntas()`. Os caminhos no início dos ficheiros são os do computador onde correram.
- `scripts/qualidade.gd`: três níveis gráficos, contador de imagens por segundo e descida automática quando o computador não acompanha. Ao fim de duas partidas sem descer, volta a experimentar o degrau de cima. No fim de cada partida escreve um resumo em `user://desempenho.txt`.
- `scripts/preparacao.gd`: cortina inicial, onde se constroem as figuras com o 3D desligado, enquanto a placa prepara os materiais por trás; só depois se desenham. `trocar()` faz o mesmo a cada arena que chega.
- O que pára o jogo ao mudar os gráficos: `directional_soft_shadow_filter_set_quality` deita fora tudo o que a placa já preparou, por isso só se chama ao abrir; e o motor só prepara por trás os materiais para a quantidade de amostras (MSAA) escrita em `project.godot`. `qualidade.gd` muda esse valor com o jogo aberto, para pedir as outras antes de serem precisas (`preparar_degrau()` quando o jogo começa a ir devagar, `preparar_maximos()` ao escolher os máximos).
- `testes/arenas.gd`: confirma, sem ecrã, que só ficam em memória o cais e a arena que se está a ver. As outras leem-se quando fazem falta, com o ecrã tapado pela maré (`_na_arena()` em `scripts/principal.gd`).
- `testes/gaivotas.gd`: confirma, sem ecrã, que as gaivotas não atravessam torres nem telhados e que só existem nas arenas com `gaivotas` ligado em `scripts/arenas.gd`. Corre-o se mexeres em `Vida.BANDOS`.
- `testes/torres.gd`: confirma, sem ecrã, que cada arena mostra as suas torres e ruínas. Confirma também os estragos.
- `ferramentas/figuras/estragos.py [cais douro serra vulcao teresa]`: as torres estragadas, `realista/estragos_<arena>.glb`. Lê as torres já feitas, morde-lhes bocados, abre rachas e junta entulho; onde cada uma se parte está em `estragos_torres.py`. Demora poucos segundos e tem de se correr outra vez sempre que as torres de uma arena mudarem. No jogo, `Tropa.fase()` diz a fase (a metade e a um quarto da vida) e `Realista.estragar()` troca só as malhas, com os mesmos materiais, para nada parar. `testes/estragos.gd` fotografa as três fases lado a lado; `testes/ambiente.gd` e `testes/peso.gd` aceitam `--estragos`.
- `testes/ambiente.gd`: fotografa só o ambiente, de vários sítios. Com `-- --arena=1`, `2` ou `3`, este, o `peso.gd` e o `paragens.gd` usam o Douro, a Serra ou o Vulcão. Para outro sítio: `-- pasta nome=x,y,z,x,y,z,abertura` (onde está a câmara, para onde olha e o ângulo).
- `testes/realista.gd`: tira imagens das figuras novas. `testes/peso.gd` mede o peso de uma partida e `testes/qualidade.gd` confirma a descida e a subida automáticas. `testes/paragens.gd` confirma que nada obriga a placa a preparar materiais a meio da partida; corre-o sempre que juntares um material ou um efeito. Com `-- --maximos` usam os gráficos máximos.

## Primeira abertura de uma versão

Da primeira vez que uma versão corre num computador, a placa prepara os efeitos todos e o jogo fica com uns 400 a 600 MB de RAM a mais até fechar. Por isso `scripts/preparacao.gd` prepara tudo, guarda `preparado` em `user://opcoes.cfg` e reinicia o jogo uma vez, com as mesmas opções com que foi aberto (som desligado, tamanho da janela, o que vem depois de `--`). Só acontece no jogo exportado. Para o repetir, muda-se a versão ou apaga-se essa linha.

Nos gráficos máximos, os menus desligam os reflexos e o ricochete miúdo (`Qualidade._reflexos()`); voltam quando a partida começa.

## Fazer o ficheiro para Windows

O jogo leva os sombreadores já preparados, para o primeiro arranque ser mais rápido. Isso só funciona a exportar com ecrã; num computador sem ele: `xvfb-run -a godot --rendering-method forward_plus --editor --path . --export-release Windows ficheiro.exe`. Com `--headless` o jogo também sai, mas sem eles.

No Windows o jogo desenha com DirectX 12 (`rendering_device/driver.windows` em `project.godot`), porque em Vulkan o controlador da NVIDIA gastava mais 1,2 GB de RAM no mesmo menu. Os sombreadores preparados para DirectX 12 só saem ao exportar num Windows; a partir do Linux o jogo sai sem eles, e o primeiro arranque de cada versão demora mais. Para os juntar depois de exportar, ver a secção seguinte. Para comparar com Vulkan sem exportar outra vez: `MareBrava.exe --rendering-driver vulkan`.

## Juntar os efeitos já compilados para DirectX 12

Corta a primeira abertura de cada versão para cerca de metade (75 para 36 s no PC-VEGAS, com a maior paragem de 37 para 14 s) e soma uns 58 MB ao jogo.

1. Exportar uma cópia com outro nome de projeto (`application/config/name`, por exemplo "MB Medidas novo"), para ter dados à parte, e abri-la uma vez no Windows.
2. Copiar de `%APPDATA%\Godot\app_userdata\<nome>\` a pasta `shader_cache`.
3. `python3 ferramentas/entrega/juntar_efeitos.py JOGO.exe SAIDA.exe shader_cache=.godot/shader_cache`

Os efeitos dependem do código dos `.gdshader`, dos materiais e da versão do Godot. Os que mudaram desde então são compilados outra vez pelo jogo, sem erro: uma pasta antiga ainda serve, só ajuda menos.

Para medir no PC: `testes/medidor.gd` como autoload numa cópia dessas e `ferramentas/entrega/medir.ps1`.

## Pôr uma versão nova no PC do Quinas

O jogo está em `Ambiente de Trabalho\Mare Brava\MareBrava.exe`, com o atalho "Maré Brava" ao lado da pasta. O atalho aponta sempre para esse ficheiro, por isso uma versão nova só troca o `.exe`.

1. `python3 ferramentas/entrega/preparar.py ANTIGO.exe NOVO.exe SAIDA` compara as duas versões e deixa em `SAIDA` só o que mudou, em partes de 20 MB. Com `-` no lugar do antigo, prepara o jogo inteiro.
2. Copiar `SAIDA` para `Mare Brava\envio\<versão>\`.
3. Dentro da pasta `Mare Brava`: `python3 envio/<versão>/aplicar.py . envio/<versão>`. Só troca o jogo depois de confirmar que ficou igual ao original, e guarda a versão de antes em `MareBrava-anterior.exe`.

O envio só fica pequeno (cerca de 4 MB) se a versão nova for exportada com a mesma pasta `.godot/` da anterior. Se o Godot importar tudo de novo, os modelos e as texturas saem diferentes e o envio passa dos 250 MB.
