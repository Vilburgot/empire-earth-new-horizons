# Ambulância com modelo da instalação local de GTA

[English](en/28-ambulancia-modelo-local.md) | **Português (Brasil)**

Esta personalização usa a geometria da ambulância da instalação local de GTA San Andreas, a pedido do mantenedor. Os arquivos originais do GTA são lidos, sem modificar o jogo de origem. A conversão fica separada dos recursos próprios e redistribuíveis do New Horizons.

## Visual e funcionamento

A carroceria, cabine e rodas vêm do modelo local. Peças de colisão, versões de baixa resolução e peças danificadas duplicadas não entram no veículo normal. O conversor adapta escala, orientação e animações ao formato CEM do Empire Earth, com 18 quadros para repouso, movimento e destruição.

As inscrições de San Andreas e as placas originais são retiradas dos materiais usados no veículo. A pintura recebe faixa vermelha na versão clássica e azul na versão da Era Digital, com símbolo médico sem identificação de cidade. O modelo continua sendo a mesma unidade Ambulance, produzida no Hospital; não há uma compra adicional.

Custo, vida, velocidade e atendimento permanecem os do New Horizons: 500 de ouro, 800 de ferro, 600 HP, velocidade 18 e cura automática após dois segundos parada, usando a área do hospital. A troca de visual na Era Digital permanece. A conversão visual não acrescenta passageiros ou ataque.

## Uso local e distribuição

Os modelos convertidos e as texturas derivadas permanecem no workspace privado e na instalação local, com backup para retorno. Não são incluídos no Git ou nos arquivos públicos da release. O empacotador consulta os modelos próprios em `assets/ambulance`, evitando capturar por engano a personalização GTA instalada na máquina de desenvolvimento.

O material convertido requer os arquivos da própria instalação de GTA. Ele não recebe a licença GPL do código do New Horizons. Uma futura versão pública com aparência semelhante precisa de recurso próprio ou de autorização de distribuição compatível.

## Verificação

O teste usa cópias isoladas dos dois jogos para conferir produção, desconto dos recursos, cura parada, suspensão em movimento, troca na Era Digital e carregamento dos modelos. Capturas dentro do motor permitem conferir o resultado além da prévia do Blender. O registro local identifica arquivos, hashes, backup e resultados; ele não contém os modelos ou texturas protegidos.

Para restaurar uma instalação que recebeu esta etapa após a atualização do Age of AI, reverta primeiro o visual GTA e depois, se necessário, a atualização do Age of AI. Isso mantém o manifesto de arquivos coerente com cada backup.
