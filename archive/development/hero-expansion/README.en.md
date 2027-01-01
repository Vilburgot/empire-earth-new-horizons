# Epoch-roster development

**English** | [Português (Brasil)](README.md)

This folder preserves scripts for the local character expansion on Age of AI `afa962e82a976a9fc3f081b7f86346406214d182`. It is not a standalone installer. Preparation reads an existing New Horizons installation and writes staging files; tests use an isolated copy of both games.

`prepare_heroes.py` adds objects, graphics, buttons, recruitment technologies and text. It reuses vacant object positions and rebuilds the table by ID while preserving earlier objects. `hero_tables.py` contains the binary readers and writers used during this stage. These scripts retain the workspace paths used for their runs.

`test_heroes_native.py` walks the epochs, loads models and queries native recruitment. `probe_hero_behaviors.py` records walking and attack frames and measures damage to a hostile target. Tests use diagnostic orders and resources; do not run them during a personal match.

The [art generator](../../../tools/generate_hero_assets.py) and [catalog](../../../assets/heroes/catalog.json) are the sources for skins, geometry and icons. Internal IDs differ between Empire Earth and AoC because the games have different vacant positions. Prepared plans record that mapping. AoC also needs the verified type-table expansion and matching DLL.

See the [gameplay chapter](../../../docs/en/29-herois-por-epoca.md) for access, costs, Archery Range changes and testing limits. This stage remains separate from public installer 2.6.0.
