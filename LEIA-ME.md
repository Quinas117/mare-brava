# Maré Brava

Projeto em Godot 4.8. Abre o Godot, escolhe Importar e aponta para `project.godot`. F5 corre o jogo.

- `scripts/cartas.gd`: todos os números das cartas e das torres. É o melhor sítio para experimentar mudanças.
- `scripts/partida.gd`: regras. `scripts/adversario.gd`: o computador.
- `scripts/bonecos.gd`: figuras e torres de loiça. `cenario.gd` e `azulejos.gd`: arena, rio e casario. `arena.gd`: animações e efeitos (`enxame.gd` desenha de uma vez os cacos, o pó e o fumo). `barras.gd` e `mao.gd`: vida, cartas e energia. `desenho.gd`: cores. `moldura.gd`: cercadura de azulejos dos menus.
- `scripts/escolha_baralho.gd` e `baralhos.gd`: escolher e guardar o baralho.
- `testes/regras.gd` e `testes/equilibrio.gd`: correm sem ecrã, com `godot --headless --path . -s res://testes/regras.gd`.
- `scripts/sons.gd`: música e efeitos. Os ficheiros de `sons/` são originais e saem de `ferramentas/sons.py`, sem gravações de terceiros.
- `testes/desempenho.gd`: mede arranque, tempo por imagem e peças desenhadas numa partida sempre igual.

## Aspeto realista (ramo realista)

- `scripts/realista.gd`: luz, materiais, arena e figuras realistas. `FIGURAS` diz que cartas já estão refeitas; as outras usam `bonecos.gd`.
- `realista/`: modelos, texturas, sombreadores e imagens das cartas. As licenças estão em `realista/LICENCAS.md`.
- `ferramentas/figuras/`: scripts de Blender que fazem os modelos. `figuras.py craque` monta corpo, roupa, esqueleto e animações; `arena_jogo.py` faz a arena. Os caminhos no início dos ficheiros são os do computador onde correram.
- `testes/realista.gd`: tira imagens das figuras novas. Com `-- --leve` corre sem a luz de ricochete.
