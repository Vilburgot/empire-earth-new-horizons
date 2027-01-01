# Age of AI atual: integração da revisão afa962e8

[English](en/27-atualizacao-ageofai-afa962e8.md) | **Português (Brasil)**

Em 01/01/2027, a atualização local do New Horizons passa de `00166b3715e0dd40fb9b91caa3e5bdd9b4685e69` para `afa962e82a976a9fc3f081b7f86346406214d182`, o HEAD consultado do Age of AI. São 227 commits novos e 407 arquivos alterados no upstream. O changelog dessa revisão já identifica o trabalho atual como **0.4 em desenvolvimento**. Esta integração fica separada da release pública 2.6.0, que conserva os binários e comprovantes originais.

## O que muda na partida

O Age of AI recebeu mudanças extensas. Elas se somam aos recursos do New Horizons; os resultados dos testes anteriores do upstream não são benchmarks executados por este projeto.

| Área | Funcionamento e efeito para o jogador |
|---|---|
| Movimentação e formações | Revisões de rotas, passagens estreitas, portões, lugares das formações e colisões procuram reduzir aglomerações e desvios. O duplo clique direito pode enviar as unidades diretamente ao ponto, sem esperar pela formação, conforme a opção de movimento ativa. |
| Trabalho dos aldeões | Um clique em mina, arbusto ou celeiro distribui apenas a quantidade de cidadãos que encontra trabalho e mantém os excedentes selecionados para outra ordem. Cidadãos enviados para popular construções podem receber novas tentativas se o deslocamento parar. |
| Economia da IA | O computador dimensiona trabalhadores conforme o trabalho disponível, revisa suas reservas e dá prioridade a tropas quando seu território é invadido. Há correções de contagem dos cidadãos após carregar saves. |
| Combate | Bombardeiros e submarinos lançadores revisam seus alvos. A retirada de feridos e a previsão de tiros contra unidades em movimento também receberam ajustes. |
| Diplomacia | A tela própria permite negociar paz entre outros jogadores. As personalidades têm regras e falas mais específicas; as falas acompanham as épocas. Disputas por território, invasão em tempo de paz e preparação secreta de guerras passam a pesar nas decisões. |
| Salvamento e desempenho | O upstream passou a guardar mais estado, incluindo destroços, conversas e personalidades. Há correções relacionadas à câmera em mapas grandes e à atualização da interface em partidas extensas. |

Os comandos do jogador continuam manuais. Novos comportamentos da IA dependem de época, personalidade, configurações e situação militar; uma verificação de integração não demonstra o equilíbrio de todas essas decisões em partidas longas.

## Clique nas minas e Advanced Mining

O novo controle `gather_places` vem ligado na configuração upstream. Ao clicar numa mina com muitos cidadãos selecionados, o jogo envia os mais próximos até preencher as vagas e deixa os demais selecionados. Trabalhadores a caminho também reservam lugares. Isso facilita distribuir um grupo por várias minas.

O cálculo upstream consultava apenas o limite global da tabela. No New Horizons, a mineração normal usa **12**, mas o **Advanced Mining permite 16 no AoC**. A integração consulta a cota específica do jogador ao distribuir trabalhadores nas minas. Arbustos, fazendas e população das construções conservam suas próprias regras; o bônus não transforma esses outros limites em 16.

`gather_places=0`, em `[general]` de `ageofai.ini`, restaura o envio original do grupo. Essa opção é diferente de **Initiative**: o clique distribui uma ordem dada pelo jogador; Initiative procura minério para homens que ficaram 30 segundos sem ordem nem carga. Os dois sistemas respeitam a capacidade da mina. Desligar Initiative continua preservando ordens manuais e recuperação de mineração parada.

## Personalizações preservadas

- Até 250 cidadãos nos mapas originais ampliados e 1.000 pontos de civilização.
- Cota normal 12 e Advanced Mining 16 no AoC; Rock Thrower combatente e minerador animado; recuperação de coleta parada.
- Círculos de Initiative e Search Range, cinco alcances, estados mistos, ajuda e preferências individuais salvas.
- Cargo Truck com capacidade 12 e Staff Car com velocidade 18–21 na Siege Factory desde WW1.
- Elite Units Department com catálogo especial e uma sede construível por jogador no AoC.
- Ambulance no Hospital, custo de 500 de ouro e 800 de ferro, cura após dois segundos parada e modelo moderno na Era Digital.
- Ajustes dos mísseis e conjunto completo de 220/226 WAVs, incluindo as vozes robotizadas do AoC.

## Configuração e saves

A atualização mescla o INI novo com os valores existentes. A preferência local `diplomacy_screen=0` é preservada, embora o padrão upstream agora seja 1. Quem quiser a tela nova pode habilitá-la em `[general]`; as novas opções não exigem ligar um modelo de linguagem. Os áudios do New Horizons continuam sendo WAVs prontos.

O bloco `g_gold_policy` permanece junto dos novos dados do upstream, totalizando **78 blocos fixos de persistência**. A migração de saves é verificada em uma cópia isolada, com preferências diferentes para dois cidadãos. Preserve o `.ees` e o `.ageofai` juntos e guarde uma cópia antes de experimentar versões diferentes.

## Fontes, build e validação

Árvore de desenvolvimento: `work/ageofai-update-afa962e8`. A árvore `00166b37` permanece preservada. As alterações estão em [fontes e patch](../archive/source/new-horizons-afa962e8/README.md); os relatórios ficam em [reports/new-horizons-afa962e8](../reports/new-horizons-afa962e8/).

A integração mantém os novos blocos de persistência e regenera os cabeçalhos. O gerador de layout também memoriza consultas de macros já resolvidas, evitando repetir buscas no código inteiro; a regra que produz os hashes permanece a mesma. A compilação usa llvm-mingw 20261202, alvo i686, e os verificadores do upstream.

Os testes separam carregamento de saves, controles, mineração, ambulâncias e áudio. A aplicação local exige jogos fechados, confere o estado anterior e cria backup antes da escrita. O script de restauração verifica os hashes antes de retornar e protege edições posteriores. O relatório de conclusão registra os resultados efetivamente obtidos e o backup criado.

O jogo continua x86, com até 4 GiB de espaço virtual por processo via LAA. O gerador próprio mantém seu limite de 100 cidadãos. Multiplayer, campanhas completas, todas as combinações de bônus e o voo normal do míssil especial 750 continuam exigindo validação própria. Esta etapa não publica um instalador novo; a próxima release deverá continuar completa, cumulativa e testada desde todas as versões gerenciadas suportadas.

## Referência upstream

[Age of AI na revisão adotada](https://github.com/Grille/Empire-Earth-Age-of-AI/tree/afa962e82a976a9fc3f081b7f86346406214d182) · [Changelog dessa revisão](https://github.com/Grille/Empire-Earth-Age-of-AI/blob/afa962e82a976a9fc3f081b7f86346406214d182/docs/changelog.md).
