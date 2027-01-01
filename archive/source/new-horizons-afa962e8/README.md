# Fontes do New Horizons sobre Age of AI afa962e8

[English](README.en.md) | **Português (Brasil)**

Esta pasta conserva 16 arquivos modificados sobre `afa962e82a976a9fc3f081b7f86346406214d182`. Inclui mineração, controles, atendimento móvel, integração do limite de mineração no novo clique de distribuição de trabalhadores e uma otimização do gerador de persistência. O patch foi aplicado a uma cópia limpa da revisão e comparado com os arquivos usados na compilação. Os hashes estão em `manifest.json`.

Para reconstruir, aplique `new-horizons.patch` sobre uma cópia limpa desse commit com `git apply`. Configure `CC` e `WINDRES` para llvm-mingw 20261202, alvo i686, e `PY` para Python; execute `sh build.sh`. O build regenera 78 blocos fixos de persistência e os comandos de teste. A memória de consultas de macros no gerador reduz buscas repetidas sem mudar a regra dos hashes.

A DLL resultante tem SHA-256 `a97c6052afab52dfb390ec34772eb646f593d8bd4344d1fc85e21722c7bbf04b`. Ela depende dos bancos, mapas, ícones, modelos e áudios correspondentes do New Horizons. Copiar apenas a DLL para o vanilla não instala o conjunto.

A atualização local foi testada nos dois jogos antes da aplicação, incluindo saves da base 00166b37, preferências dos cidadãos, mineração 12/16, animação e combate do Rock Thrower, ambulâncias e áudios. Veja [o capítulo 27](../../../docs/27-atualizacao-ageofai-afa962e8.md) e [os relatórios](../../../reports/new-horizons-afa962e8/).

Os recursos opcionais extraídos da instalação local de GTA San Andreas não integram esta pasta, o repositório ou as releases. O código derivado do Age of AI conserva GPL-3.0 e sua permissão adicional de integração. Não há arquivos originais do Empire Earth nesta pasta.
