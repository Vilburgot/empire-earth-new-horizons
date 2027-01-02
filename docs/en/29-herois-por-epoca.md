# Fictional characters across the epochs

**English** | [Português (Brasil)](../29-herois-por-epoca.md)

This local expansion adds ten fighters per epoch: 140 in Empire Earth and 150 in Art of Conquest, which includes the Space Age. The roster mixes films, comics, games and anime. Epoch placement is an adaptation for gameplay: fantasy characters use period-appropriate weapons and statistics without importing every power from their original stories.

## Recruitment

Look for the characters at the **Barracks** in every epoch. Those with bows, firearms and other ranged weapons also appear at the **Archery Range** from the Stone Age on. Each epoch offers between 5 and 15 characters. Through 2.7.3, ranged characters were only at the Archery Range, and everyone vanished from the menu after a normal epoch advance or after loading a saved game; the fix is not in the public installer yet. Elite Units Department is not required. Its headquarters and existing catalog retain their own rules.

The Archery Range remains constructible in later epochs to serve this roster. Its original units retain their production epochs. Each new character can be recruited only during the epoch listed in the catalog (Spear, Ayla, Ka-Zar, Shanna, Tarzan and Dar cover both the Prehistoric and Stone Ages). Characters already produced remain after advancement, while the menu offers the next epoch's group. This keeps the recruitment menu manageable.

All players receive the same resource and epoch requirements. Data availability adds no specific strategy for computer players to recruit these characters.

## Costs and combat

Each character uses **two population slots**. Costs increase with the epoch: food and gold throughout, iron from the Copper Age, and wood for bow and throwing profiles. Base production starts at 45 seconds and increases by 1.5 seconds per epoch. Each game's technical plan records individual values.

Profiles use native melee, projectile or firearm combat rules. They add no invulnerability, free production, supernatural abilities or exclusive voice lines. Voices and combat effects come from the native donor profile. A staff represents a ranged attack; it does not introduce a magic system. These units do not inherit the Rock Thrower's mining role.

## Models, skins and icons

All 150 models were rebuilt after version 2.7.0 to match the look of Empire Earth units. They have between **298 and 438 triangles** (median 362). The original on-foot units measured range from 150 to 245, and mounted heroes from about 340 to 400. The extra geometry went into hair, capes, hats, skirts and weapons. Textures are painted at 128×128, against 64×64 for most originals, with shadows, folds and wear drawn in. Part of each character's clothing takes the player color.

Each model has 28 animation frames covering idle, walking, attacking and dying. The attack pose depends on the weapon, with its own firing and impact points. The recruitment icon is a waist-up portrait of the model itself. Original units have ten levels of detail; each character uses a single model at every distance. Each one is described by a line in [looks.txt](../../assets/heroes/looks.txt); to change an appearance, edit the line and run the generator. Installer 2.7.1 ships these models; 2.7.0 has the earlier ones.

![Character roster by epoch](../../assets/heroes/roster-preview.png)

## Integration and limits

The implementation fills vacant object-database positions and preserves previously defined objects. AoC needs its internal type table expanded from 871 to 896 entries. This belongs to the local integration and requires the matching DLL; copying only databases or models is insufficient.

The roster first went into the local build on 1 January 2027 and has shipped in the installer since version 2.7.0. Native tests loaded and queried recruitment for 140 characters across the base game's 14 epochs and 150 across AoC's 15. Saves containing the complete rosters reloaded every model with the optimized binary. Testing also covered earlier saves, buttons and descriptions for the ten initial characters, walking and actual damage in three combat profiles in both games.

The [completion report](../../reports/hero-expansion/completion.json), [asset verification](../../reports/hero-expansion/assets.json), and [Empire Earth](../../reports/hero-expansion/plan-ee.json) and [AoC](../../reports/hero-expansion/plan-aoc.json) plans record the results. Application changed 883 files, including the convenience copy of the DLL at the collection root, with backup `backup-new-horizons-heroes-20270101-014930`; the subsequent manifest check found zero mismatches. Restoration was rehearsed on an isolated copy, including a second run with no pending changes.

Up to 2.7.1, the characters pointed to improvement table -1, which does not exist in `dbupgrade.dat`. The game uses that number without checking it, so a match could crash when the AI looked for improvements for them. Since 2.7.2, each one uses the table of the original unit it is based on. The [AI test](../../tests/probe_installed_hero_ai.py) checks every character's table inside the running game and lets the AI buy improvements; the [result](../../reports/hero-expansion/ai-improvements.json) covers both games.

The missing menu entries came from the `Unlocked by tech` field, which held -1; original units use 0. The full Barracks list exceeds 200 entries, the database limit, so the executable carries the whole list in its `.eevox` section. The [test results](../../reports/hero-expansion/barracks-fix/native.json) cover every epoch in both games, recruiting with a mouse click, a paid epoch advance, saved games, and lines loaded on selection and orders.

The full AoC epoch traversal used the diagnostic build; complete-roster reload tests and AoC behavior tests used the optimized DLL. Multiplayer, long campaigns, competitive balance and every possible character matchup remain unvalidated. The [integration source manifest](../../archive/source/new-horizons-heroes-afa962e8/manifest.json) preserves 18 modified files and a patch that applies to upstream. Test scripts remain in the [development archive](../../archive/development/hero-expansion/README.en.md).

Characters and fictional settings remain the property of their respective owners. These models are original fan art; this stage contains no models extracted from the represented films or games. The ambulance extracted from the local GTA installation is a separate customization and is excluded from this roster's redistributable assets.

The [full catalog](../../catalogs/herois-por-epoca.en.md) lists characters, sources, epochs and producers. The [model generator](../../tools/generate_hero_assets.py) and [structured catalog](../../assets/heroes/catalog.json) record how the assets are built.
