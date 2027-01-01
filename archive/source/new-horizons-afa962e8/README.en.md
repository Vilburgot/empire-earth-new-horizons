# New Horizons sources on Age of AI afa962e8

**English** | [Português (Brasil)](README.md)

This directory preserves 16 modified files against `afa962e82a976a9fc3f081b7f86346406214d182`: mining, controls, mobile healing, per-player mining limits for the new worker-distribution click and a persistence-generator optimization. The patch was applied to a clean copy and compared with build sources. Hashes are in `manifest.json`.

Apply `new-horizons.patch` to a clean checkout using `git apply`. Set `CC`/`WINDRES` to llvm-mingw 20261202 targeting i686, and `PY` to Python, then run `sh build.sh`. It regenerates 78 fixed persistence blocks and test commands. Caching macro lookups avoids repeated searches without changing hash-generation rules.

Resulting DLL SHA-256: `a97c6052afab52dfb390ec34772eb646f593d8bd4344d1fc85e21722c7bbf04b`. It requires corresponding New Horizons databases, maps, icons, models and audio. Copying only the DLL onto vanilla does not install the complete addon.

Both games were tested before local application, including 00166b37 saves, citizen preferences, mining 12/16, Rock Thrower animation/combat, ambulances and audio. See [chapter 27](../../../docs/en/27-atualizacao-ageofai-afa962e8.md) and [reports](../../../reports/new-horizons-afa962e8/).

Optional assets extracted from a local GTA San Andreas installation are excluded from this directory, repository and releases. Derived Age of AI code retains GPL-3.0 and its additional integration permission. No original Empire Earth files are included here.
