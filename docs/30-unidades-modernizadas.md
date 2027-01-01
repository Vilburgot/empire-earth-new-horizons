# Unidades originais modernizadas

[English](en/30-unidades-modernizadas.md) | **Português (Brasil)**

O New Horizons pode melhorar os modelos das unidades a pé e montadas do próprio Empire Earth. Cabeças, mãos, ombros e pernas ficam mais arredondados, e as texturas ganham resolução. Rosto, roupa, animações e cor do jogador continuam os da unidade original. Custos, atributos e regras não mudam.

![Antes, à esquerda, e depois, à direita, na câmera do jogo](../assets/units/before-after-in-game.png)

## Como usar

O instalador 2.7.0 não faz isso. As unidades modernizadas derivam da arte do jogo, e este projeto não distribui essa arte. Por isso publicamos uma ferramenta que lê o `data.ssa` da sua instalação e gera os arquivos no seu computador. Ela precisa de Python 3, numpy e Pillow.

Para gerar numa pasta `modernized-units` e conferir, sem tocar no jogo:

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold"
```

Para gerar e instalar, feche o jogo e acrescente `--apply`. A pasta indicada deve ser a que contém `Empire Earth` e `Empire Earth - The Art of Conquest`.

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --apply
```

A instalação cria uma pasta `backup-units-DATA-HORA` dentro da coleção. Para voltar ao visual anterior, use o nome dessa pasta:

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --undo backup-units-DATA-HORA
```

Os arquivos gerados são para uso pessoal. Não os redistribua.

## O que muda nos arquivos

A ferramenta processa 160 dos 161 modelos `men_*` dos dois jogos e as 212 texturas deles. A mediana passa de 207 para 1.358 triângulos por modelo. As texturas, quase todas de 64×64 ou 128×128, ficam em 256×256, com bordas mais nítidas e um detalhe leve de tecido, pele ou metal.

Os triângulos novos seguem a curvatura que as normais do modelo já indicavam, em todos os quadros de animação. Modelos com dez níveis de detalhe usam a malha nova nos quatro primeiros e a original nos demais, que o jogo pode escolher à distância.

O jogo lê arquivos soltos em `Data/Models` e `Data/Textures` antes dos que estão no `data.ssa`. O pacote original não é alterado. Ao todo são 701 arquivos, cerca de 600 MB.

## Testes e limites

Numa cópia isolada, criamos 120 dos 122 tipos de unidade do Empire Earth e 149 dos 151 do Art of Conquest que usam esses modelos. Todos carregaram, e continuaram presentes depois de salvar e reabrir a partida. O x10 Engineer não surgiu no teste em massa, mas surgiu quando criado sozinho. O x10 Richthofen não pôde ser criado pela ferramenta de teste. Os relatórios estão em [Empire Earth](../reports/unit-modernization/full-ee.json) e [Art of Conquest](../reports/unit-modernization/full-aoc.json).

Num teste com 317 unidades, 13 delas de modelos refinados, a memória subiu cerca de 15 MB. Não medimos quadros por segundo, e não testamos combate com essas unidades, campanhas nem multiplayer. `men_priest_11` usa um formato antigo e mantém o modelo original. Veículos, navios, aviões, animais e prédios não são processados.
