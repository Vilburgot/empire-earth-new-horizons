# Regras permanentes de manutenção

## Identidade do projeto

- O nome público é **Empire Earth: New Horizons**, escolhido em 14/12/2026. Usá-lo nos novos textos e interfaces.
- O repositório é `Vilburgot/empire-earth-new-horizons`. Usar esse endereço em novos links e operações Git. O endereço anterior redireciona ao novo; os recibos históricos preservam as URLs verificadas na época.
- Empire Earth Gold Customizations é o nome anterior. Preservar nomes históricos, links publicados, identificadores de instalação, a pasta `.ee-gold-customizations` e formatos de save para manter compatibilidade. Uma mudança de nome não deve criar uma segunda instalação nem perder backups.
- Animais adicionais estão reservados para uma etapa futura. O levantamento do Extra Animals é pesquisa; não incorporar esses recursos nesta atualização.

## Publicação de versões

- Toda release futura deve ser um pacote completo, cumulativo e offline. O mesmo EXE deve detectar a instalação e instalar sobre o jogo vanilla compatível ou atualizar diretamente versões gerenciadas anteriores suportadas.
- Nunca exigir instalação de releases intermediárias, Age of AI separado, pacotes de voz adicionais ou Python no computador do jogador. Incluir todos os componentes necessários do mod, sem distribuir o jogo original.
- Antes de publicar, validar instalação limpa e salto direto de cada versão gerenciada suportada, incluindo a mais antiga. Preservar preferências, backups originais, rollback, desinstalação e recuperação de operação interrompida. Guardar relatórios por caminho e conferir o SHA-256 do EXE que será publicado.
- Não publicar se algum caminho suportado depender de uma atualização intermediária. Manter manifestos e mecanismos de migração para as versões suportadas. Limitações legadas devem ser explícitas; nunca contornar verificações de integridade para forçar instalação.
- Atualizações continuam manuais: o jogador baixa o EXE no GitHub e o executa. A detecção e aplicação pelo instalador são automáticas; não acrescentar busca de versões, downloads ou updates silenciosos em segundo plano.
- Consultar [o contrato de updates](docs/20-atualizacoes-manuais.md) e [as orientações de contribuição](CONTRIBUTING.md). Aplicar as mesmas regras a correções pequenas e releases maiores.

## Textos para o GitHub

- Usar sempre a habilidade `humanizer:humanizer` ao redigir ou revisar textos deste projeto destinados ao GitHub. Isso inclui README, guias, documentação técnica, changelog, notas de release e descrições de atualizações ou pull requests.
- Ler as instruções da habilidade antes de aplicá-la. Se ela não estiver no caminho informado, procurar a instalação disponível e avisar caso não seja encontrada; não tratar a revisão como concluída sem aplicá-la.
- Manter toda a documentação pública em inglês e português brasileiro, incluindo capítulos técnicos e históricos. O README padrão e a entrada do GitHub são em inglês, com links de seleção para português. Preservar URLs antigas dos capítulos portugueses. Usar `docs/languages.json` para registrar os pares e conferir a cobertura. Escrever de forma natural e direta nos dois idiomas, mantendo a precisão técnica. Explicar o que mudou, por que mudou e como foi testado, sem depender do histórico da conversa.
- Preservar comandos, código, caminhos, links, nomes, IDs, números, hashes, atribuições, citações e limites dos testes. Não reescrever textos oficiais de licença nem alterar dados gerados para ajustar o estilo.
- Fazer a revisão antes de publicar e conferir se a edição manteve o sentido e os detalhes necessários para instalar, usar ou modificar o projeto.
- Escrever para quem nunca teve contato com o projeto. Toda função nova ou alterada precisa de uma explicação: o que é, por que existe, como acessar e usar, valores padrão, requisitos, limites e efeito na jogabilidade. Traduzir ou explicar nomes em inglês na primeira menção e incluir um exemplo quando ajudar.
- Manter o [guia de funções e jogabilidade](docs/23-guia-de-funcoes-e-jogabilidade.md) atualizado junto de cada mudança. O changelog e as notas de release devem explicar o comportamento e apontar para o guia; uma lista de nomes técnicos ou arquivos alterados não basta. Diferenciar recursos exclusivos do AoC, comportamento automático e ordens manuais, além de testes feitos e resultados ainda não demonstrados.

## Controles circulares

A versão 2.3.0 reúne os controles circulares de Initiative/Search Range, os 27 SSTs e as demais personalizações. A autorização para publicar foi dada após a conferência final. O capítulo 22 e os relatórios registram os testes; preservar também o histórico do desenvolvimento local.

A versão 2.4.0 mantém esses controles e integra o Age of AI 7e6164b. O nome do EXE passa a ser EmpireEarthNewHorizons-Setup; os EXEs 2.0/2.1/2.2/2.3 usam o prefixo anterior. Preservar essa distinção ao testar atualizações futuras.

A versão 2.5.0 usa o mesmo prefixo NewHorizons e inclui ambulâncias, ajustes nucleares e seis vozes robotizadas adicionais só no AoC. Preservar setup/compatibility/2.4.0.json. A matriz da 2.5.0 cobre instalação limpa e saltos diretos de 2.0.0 a 2.4.0; o míssil 750 tem atributos conferidos, mas seu voo normal ainda não está demonstrado. Manter essa limitação nas explicações até um teste conclusivo.

Em 18/12/2026, a instalação local avançou a base do Age of AI de `7e6164b` para `00166b37` (`work/ageofai-update-00166b37`, DLL `a35fd15d...`, capítulo 26), mantendo todas as funções da 2.5.0, ainda sem commit, push ou novo instalador público. Não reaplicar o EXE 2.5.0 sobre esta instalação local. Quando uma futura release for autorizada, incluir os binários e `config/` da `00166b37`, salvar `setup/compatibility/2.5.0.json` e validar instalação limpa e saltos diretos desde `2.0.0` até `2.5.0`.

A versão 2.6.0 incorpora a base 00166b37 ao instalador completo e acrescenta documentação pública bilíngue, com inglês por padrão e português selecionável. A publicação foi autorizada. Preservar o manifesto de compatibilidade 2.5.0, os comprovantes históricos e a matriz de saltos diretos 2.0.0–2.5.0. A exigência de textos em dois idiomas e revisão humanizer vale para as próximas atualizações.

Em 01/01/2027, a instalação local recebeu `afa962e82a976a9fc3f081b7f86346406214d182`, com restauração e testes nativos registrados em `reports/new-horizons-afa962e8`. O backup é `backup-new-horizons-20270101-010713`. A personalização seguinte usa a ambulância exata da instalação local de GTA, convertida sem a identificação de San Andreas: backup `backup-new-horizons-gta-local-20270101-011805`, relatório `reports/local-gta-ambulance`. Os modelos e texturas derivados do GTA ficam somente no workspace privado e no jogo instalado; não copiar para o repositório, pacotes ou releases. O builder recusa bancos que referenciem `nh_gta_local_palette` e usa os modelos próprios de `assets/ambulance` para pacotes públicos.

O elenco adicional autorizado reúne dez personagens por época, misturando filmes, quadrinhos, jogos e anime. São 140 unidades no jogo base e 150 no AoC, usando produtores normais, inclusive antes da Idade Média. `assets/heroes/catalog.json` e `tools/generate_hero_assets.py` registram a arte própria; IDs de catálogo não equivalem aos IDs nativos dos dois jogos. A etapa é local e depende de validação antes de instalação/publicação. Os capítulos 27–29 e os catálogos novos têm pares EN/PT; a release pública 2.6.0 continua congelada. Não executar o instalador 2.6.0 sobre o desenvolvimento local nem publicar um novo pacote sem atualizar a matriz cumulativa.

A instalação local do elenco foi concluída em 01/01/2027: 883 arquivos, DLL `e84fe810b509b20a35185a3089493acdcc88c549e3afe6028d35f2dad998ac16` nos dois jogos e na raiz da coleção, backup `backup-new-horizons-heroes-20270101-014930`. A mesma transação inclui 290 ícones de busto nos dois jogos. Os relatórios em `reports/hero-expansion` cobrem os 140/150 modelos e recrutamentos, recarga de saves completos com a DLL O2, saves anteriores, três perfis de movimento/combate, ajuda dos botões, integridade e restauração isolada completa/idempotente. `tools/verify_hero_assets.py` verifica os 450 recursos próprios e as fontes arquivadas. O AoC usa tabela de tipos de 896 posições; a DLL e os bancos precisam permanecer juntos. O patch completo de 18 fontes está em `archive/source/new-horizons-heroes-afa962e8` e aplica na revisão upstream limpa.

Os comprovantes de recrutamento de épocas e os de recarga são separados: o primeiro hash do save no teste antigo foi capturado antes da gravação assíncrona e é vazio; `reload-ee.json` e `reload-aoc.json` são os resultados conclusivos, com arquivos completos e preservados. Não interpretar a falha do limiar de tamanho do primeiro harness como falha do jogo. Para retorno, restaurar primeiro a etapa dos heróis, depois o visual GTA e por último a atualização do Age of AI. Os wrappers ficam em `outputs/Restore-before-heroes.ps1`, `Restore-before-GTA-ambulance.ps1` e `Restore-before-new-horizons-afa962e8.ps1` no workspace. A release pública continua 2.6.0; o builder ainda exige migração da revisão/versão e a matriz cumulativa antes de outra publicação, além do staging sem recursos GTA. Já foi preparado para incluir os 450 recursos dos personagens em pacotes futuros.
