# Ordens dos cidadãos, exploração naval e vozes dos heróis

[English](en/31-citizen-orders-and-naval-exploration.md) | **Português (Brasil)**

## Cidadãos

Clique três vezes em uma aldeã para selecionar só as aldeãs na tela. Assim, dá para mandar as aldeãs para outra tarefa sem precisar tirar os homens da seleção um por um.

**Initiative** permite que um cidadão ocioso procure pedra, ouro ou ferro nas redondezas. O recurso começa desligado para as aldeãs e ligado para os aldeões. Para mudar isso, selecione um cidadão e clique no botão redondo de Initiative. O botão **Search Range**, ao lado, define a distância da busca. O alcance inicial de ambos é 20% do mapa.

Se uma construção ficar sem trabalhadores, o mod procura um cidadão livre que consiga chegar até ela. A busca começa a até 12 casas do terreno, com preferência pelas aldeãs entre os candidatos de uma mesma faixa de distância. Se alguém precisar vir de mais longe, o jogo mostra um aviso com as coordenadas da obra. Uma construção pode ficar esperando até que um trabalhador esteja livre ou haja passagem.

Cidadãos podem se defender de até dois inimigos fracos nas redondezas, incluindo sacerdotes. Precisam de pelo menos cinco cidadãos ao alcance e três para cada inimigo. A ordem de coleta ou construção fica na fila do jogo para que eles voltem ao trabalho. Uma nova ordem ou o botão **Parar** pode substituir a fila.

**Rally Idle Citizens** é a bandeira logo à esquerda do botão de localizar cidadãos ociosos. Clique na bandeira para selecionar quem está sem trabalho. Depois, clique com o botão direito em terreno livre para marcar onde o grupo vai se reunir. Cidadãos com trabalho ou ordem na fila continuam na tarefa. Desde a 2.7.6, o instalador monta o relevo branco da bandeira com a textura original do jogo.

Na 2.7.5, o clique triplo usa a unidade que o jogo selecionou. Antes, o mod podia procurar uma unidade sob o mouse enquanto uma partida salva estava carregando, o que podia derrubar o Art of Conquest.

Cada campo pronto aceita dois trabalhadores. Clique com o botão direito no campo para preencher as duas vagas ou no celeiro para distribuir os cidadãos pelos campos ao redor. Os excedentes ficam selecionados para você mandar a outro lugar. Campos em construção continuam com um construtor, e campos robóticos seguem funcionando sozinhos.

## Barcos

Use o comando **Explore** do jogo. Quando um barco em exploração deixa de avançar, ele pode pegar um desvio curto por uma área navegável. Os barcos tentam direções diferentes e dão preferência a trechos ainda encobertos do mapa. Um navio armado pode atacar inimigos combatentes que estejam ao alcance de suas armas. A ordem de explorar fica na fila durante o desvio ou combate, e o botão **Parar** continua limpando a fila.

**Naval exploration repairs** vem desligado. Para ativar, use o Age of AI Config ou coloque `naval_explore_repairs=1` na seção `[general]` de `ageofai/ageofai.ini`. Um barco em exploração com menos de 35% de vida procura uma doca amiga alcançável. Ele fica ao alcance do reparo normal da doca até recuperar 80% da vida e então volta a explorar. Com a opção desligada, o barco continua explorando com a vida que tiver.

A recuperação automática dos barcos, a defesa dos cidadãos e a retomada de obras funcionam em partidas solo.

## Vozes

Cada herói tem cinco falas originais em inglês para seleção e cinco para confirmar ordens. As falas fazem referência ao cenário, aos objetivos e às táticas do personagem e usam vozes sintéticas. O instalador inclui os WAVs e as ligações de cada fala com o jogo. São 1.400 falas para 140 heróis no Empire Earth e 1.500 falas para 150 heróis no The Art of Conquest. Na 2.7.6, as 520 falas foram refeitas com 52 vozes do Piper VCTK, uma para cada heroína. As 980 falas masculinas usam eSpeak NG. O modelo Piper usa o corpus CSTR VCTK (CC BY 4.0). [CSTR VCTK Corpus](https://datashare.ed.ac.uk/handle/10283/3443) · [Piper voice model card](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_GB/vctk/medium/MODEL_CARD).

O instalador aceita tanto o jogo base compatível quanto uma instalação gerenciada anterior. Os arquivos de voz e as alterações nas tabelas do jogo vêm no mesmo EXE.

As alterações no Age of AI partem do commit `b06a602f` da branch do New Horizons. O arquivo de fontes da release inclui a árvore correspondente do Age of AI e o código do instalador.

## Testes em partida

Nas cópias isoladas dos dois jogos, dois cidadãos colheram comida no mesmo campo. No Empire Earth, o clique triplo em uma aldeã deixou selecionadas as duas mulheres entre quatro cidadãos visíveis. No The Art of Conquest, a bandeira de reunião selecionou três cidadãos ociosos enquanto um quarto continuou minerando. Após o ataque de um sacerdote, as trabalhadoras que lutaram voltaram ao mesmo campo.

Em outra partida, uma segunda aldeã terminou um campo depois que a primeira construtora morreu. Quando os únicos trabalhadores livres estavam mais longe, o jogo mostrou o destino da substituta e a obra foi concluída. Com os reparos navais ativos, uma jangada de guerra voltou à doca e retomou a exploração com 176 de 220 pontos de vida. Com a opção desligada, a mesma embarcação manteve a ordem Explore. Em outro teste, doze barcos começaram na mesma casa. O grupo destruiu uma embarcação inimiga e todos se afastaram da posição inicial. O barco que recebeu a ordem de parar ficou parado.
