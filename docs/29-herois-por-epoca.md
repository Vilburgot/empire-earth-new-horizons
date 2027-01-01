# Personagens de ficção por época

[English](en/29-herois-por-epoca.md) | **Português (Brasil)**

Esta expansão local acrescenta dez combatentes por época: 140 no Empire Earth e 150 no Art of Conquest, que inclui a Era Espacial. O elenco mistura filmes, quadrinhos, jogos e anime. As épocas representam adaptações para a partida: um personagem de fantasia usa armas e atributos compatíveis com o período, sem importar todos os seus poderes da ficção.

## Onde recrutar

Na Pré-História, procure os dez personagens no **Barracks**. A partir da Idade da Pedra, o **Archery Range** reúne os personagens com arcos, armas de fogo e outras armas de distância; os demais ficam no Barracks. Não é necessário escolher Elite Units Department. A sede e seu catálogo anterior continuam com suas próprias regras.

O Archery Range permanece construível nas épocas posteriores para atender esse elenco. As unidades originais desse prédio conservam suas épocas de produção. Cada novo personagem só pode ser recrutado na época indicada no catálogo; ao avançar, os personagens já produzidos continuam na partida, mas o menu oferece o grupo da nova época. Isso mantém o menu administrável.

Todos os jogadores recebem os mesmos requisitos de época e recursos. A liberação nos dados não acrescenta uma estratégia específica para o computador recrutar esses personagens.

## Custos e combate

Cada personagem ocupa **duas vagas de população**. Os custos aumentam com a época: comida e ouro em todas; ferro a partir da Idade do Cobre; madeira para os perfis de arco e lançamento. O tempo-base começa em 45 segundos e aumenta 1,5 segundo por época. Os valores individuais constam nos planos técnicos de cada jogo.

Os perfis usam as regras nativas de combate corpo a corpo, projéteis ou armas de fogo. Não há invulnerabilidade, produção gratuita, poderes sobrenaturais adicionais ou novas falas exclusivas. As vozes e os efeitos de combate vêm do perfil nativo usado como base. Um cajado representa um ataque à distância; não acrescenta um sistema de magia. As unidades não herdam a mineração do Rock Thrower.

## Modelos, skins e ícones

Os 150 modelos foram construídos proceduralmente para este projeto, com roupas, cabelo, capacetes, capas, escudos e armas definidos no catálogo. São interpretações simplificadas, entre **323 e 411 triângulos**. Para comparação, os modelos originais analisados têm 173 triângulos no Marine, 218 no Rock Thrower e 244 no Clubman. O elenco novo tem mais geometria que esses exemplos, mantendo centenas de triângulos por unidade.

Cada modelo tem 28 quadros de animação, pontos de disparo e impacto, textura própria em SST e ícone de recrutamento renderizado a partir da geometria. Os ícones usam retratos de busto para facilitar a identificação nos botões pequenos. O gerador e o catálogo permitem ajustar a aparência sem reconstruir o elenco manualmente. O preview mostra a direção visual; a aparência deve ser avaliada também na câmera normal do jogo.

![Elenco de personagens por época](../assets/heroes/roster-preview.png)

## Integração e limites

A implementação preenche posições vazias do banco de objetos, preservando os objetos definidos anteriormente. O AoC precisa ampliar sua tabela interna de tipos de 871 para 896 posições; essa alteração pertence à integração local e exige a DLL correspondente. Copiar somente os bancos ou modelos é insuficiente.

O elenco foi instalado localmente em 01/01/2027 e faz parte do instalador 2.7.0. Os testes nativos carregaram e consultaram o recrutamento de 140 personagens nas 14 épocas do jogo base e 150 nas 15 do AoC. Os saves com os elencos completos recarregaram todos os modelos no binário otimizado. Também foram verificados saves anteriores, botões e descrições dos dez personagens iniciais, caminhada e dano real em três perfis de combate nos dois jogos.

O [relatório de conclusão](../reports/hero-expansion/completion.json), a [verificação dos recursos](../reports/hero-expansion/assets.json) e os planos [Empire Earth](../reports/hero-expansion/plan-ee.json) e [AoC](../reports/hero-expansion/plan-aoc.json) registram os resultados. A aplicação alterou 883 arquivos, incluindo a cópia de conveniência da DLL na raiz da coleção, com backup `backup-new-horizons-heroes-20270101-014930`; a conferência posterior encontrou zero divergências no manifesto. A restauração foi ensaiada numa cópia isolada, incluindo uma segunda execução sem alterações pendentes.

O percurso completo de épocas do AoC usou a compilação de diagnóstico; os testes de recarga de todos os modelos e de comportamento no AoC usaram a DLL otimizada. Não há validação de multiplayer, campanhas prolongadas, equilíbrio competitivo ou de cada confronto possível entre os personagens. O [código da integração](../archive/source/new-horizons-heroes-afa962e8/manifest.json) conserva os 18 arquivos modificados e o patch aplicável ao upstream. Os scripts de teste permanecem no [arquivo de desenvolvimento](../archive/development/hero-expansion/README.md).

Os personagens e universos continuam pertencendo aos respectivos titulares. Os modelos são fan art própria; esta etapa não inclui modelos extraídos desses filmes ou jogos. A ambulância extraída da instalação local de GTA é uma personalização separada e não integra os recursos redistribuíveis deste elenco.

O [catálogo completo](../catalogs/herois-por-epoca.md) lista personagens, origens, épocas e produtores. O [gerador de modelos](../tools/generate_hero_assets.py) e o [catálogo estruturado](../assets/heroes/catalog.json) registram a construção dos recursos.
