# Desenvolvimento do elenco por época

[English](README.en.md) | **Português (Brasil)**

Esta pasta preserva os scripts da expansão local de personagens sobre Age of AI `afa962e82a976a9fc3f081b7f86346406214d182`. Não é um instalador independente. A preparação lê uma instalação New Horizons existente e escreve em staging; os testes usam uma cópia isolada dos jogos.

`prepare_heroes.py` acrescenta objetos, gráficos, botões, tecnologias de recrutamento e textos. Reaproveita posições vazias dos objetos e reconstrói a tabela por ID, preservando os objetos anteriores. `hero_tables.py` contém os leitores e escritores binários usados nesta etapa. Esses scripts conservam os caminhos do workspace em que foram executados.

`test_heroes_native.py` percorre as épocas, carrega os modelos e consulta o recrutamento nativo. `probe_hero_behaviors.py` acompanha os quadros de caminhada e ataque e mede dano em um alvo hostil. O teste usa ordens e recursos de diagnóstico; não deve ser executado durante uma partida pessoal.

O [gerador de arte](../../../tools/generate_hero_assets.py) e o [catálogo](../../../assets/heroes/catalog.json) são as fontes das skins, geometria e ícones. Os IDs internos variam entre Empire Earth e AoC porque os dois jogos têm posições vazias diferentes. Os planos preparados registram esse mapeamento. O AoC depende também da ampliação verificada da tabela de tipos e da DLL correspondente.

Consulte o [capítulo de jogabilidade](../../../docs/29-herois-por-epoca.md) para acesso, custos, mudanças no Archery Range e limites dos testes. Esta etapa permanece separada do instalador público 2.6.0.
