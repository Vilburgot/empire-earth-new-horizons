# Current Age of AI: integrating revision afa962e8

**English** | [Português (Brasil)](../27-atualizacao-ageofai-afa962e8.md)

On 1 January 2027, local New Horizons development advances from `00166b3715e0dd40fb9b91caa3e5bdd9b4685e69` to `afa962e82a976a9fc3f081b7f86346406214d182`, the Age of AI HEAD checked for this update. That is 227 commits and 407 changed upstream files. Its changelog identifies current work as **0.4 in development**. This integration stays separate from public release 2.6.0, whose binaries and evidence remain preserved.

## What changes in matches

Age of AI has changed extensively. These changes accompany New Horizons features; earlier upstream test results are not benchmarks performed by this project.

| Area | Behavior and player effect |
|---|---|
| Movement and formations | Revisions to routes, narrow passages, gates, formation positions and collisions aim to reduce crowding and detours. A second right-click can send units straight to a point without waiting for formation, according to active movement settings. |
| Villager work | Clicking a mine, forage patch or Granary assigns only as many citizens as can work there, leaving surplus citizens selected. Citizens sent to populate buildings can receive retries when their trip stalls. |
| AI economy | Worker targets follow available work, reserves are revised and soldiers take priority when AI territory is overrun. Loading fixes address duplicate citizen counts. |
| Combat | Bombers and missile submarines revise target choices. Wounded-unit withdrawal and leading shots against moving units also changed. |
| Diplomacy | The custom screen can negotiate peace between other players. Personalities have more individual rules and era-appropriate dialogue. Land pressure, peacetime trespass and secret war preparations influence decisions. |
| Saves and performance | Upstream stores more state, including wrecks, conversations and personalities. Fixes address large-map camera use and interface updates in extensive games. |

Human commands remain manual. AI behavior depends on epoch, personality, settings and military conditions; integration checks do not establish long-match balance for every decision.

## Mine clicks and Advanced Mining

New upstream `gather_places` defaults on. Clicking a mine with many citizens selected sends the nearest ones up to its available capacity and leaves the rest selected. Workers on their way reserve slots too. This helps divide a group among several mines.

Upstream's calculation read only the global table limit. New Horizons uses **12 normally** and **16 with AoC Advanced Mining**. Integration reads the player's own quota when distributing mine workers. Forage patches, farms and building population retain their own rules; the bonus does not give them a limit of 16.

`gather_places=0` in `[general]` of `ageofai.ini` restores original group dispatch. It differs from **Initiative**: a click distributes a player-issued order; Initiative seeks minerals for men idle for 30 seconds without orders or cargo. Both respect mine capacity. Disabling Initiative still preserves manual orders and stalled-mining recovery.

## Preserved customizations

- Up to 250 citizens on expanded original maps and 1,000 civilization points.
- Normal quota 12/AoC Advanced Mining 16; animated Rock Thrower mining/combat; stalled-work recovery.
- Initiative/Search Range circles, five ranges, mixed states, help and saved individual preferences.
- Cargo Truck capacity 12 and Staff Car speed 18–21 at Siege Factory from WW1.
- AoC Elite Units Department's special catalog and one buildable headquarters per player.
- Hospital Ambulance costing 500 gold/800 iron, healing after two stationary seconds and modern-model switch in Digital.
- Missile adjustments and the complete 220/226 WAV set, including AoC robotized voices.

## Configuration and saves

The update merges the new INI with existing values. Local `diplomacy_screen=0` is preserved although upstream now defaults to 1. Enable it in `[general]` to use the new screen. These features require no language model; New Horizons voices remain prepared WAVs.

`g_gold_policy` remains alongside new upstream data, totaling **78 fixed persistence blocks**. Save migration is checked in an isolated copy with different preferences on two citizens. Keep `.ees` and `.ageofai` together and retain a copy before experimenting with different versions.

## Source, build and validation

Development tree: `work/ageofai-update-afa962e8`; the `00166b37` tree is preserved. Changes are in [source and patch](../../archive/source/new-horizons-afa962e8/README.en.md); evidence is in [reports/new-horizons-afa962e8](../../reports/new-horizons-afa962e8/).

Integration retains new persistence blocks and regenerates headers. The layout generator also caches resolved macro lookups instead of repeatedly searching the entire source; hash-generation rules stay unchanged. Building uses llvm-mingw 20261202 targeting i686 and upstream checkers.

Tests distinguish save loading, controls, mining, ambulances and audio. Local application requires closed games, verifies the preceding state and creates backups before writing. Restoration checks hashes and protects subsequent edits. The completion report records actual results and the created backup.

The game remains x86, with up to 4 GiB virtual address space per process through LAA. Age of AI's own generator retains its 100-citizen cap. Multiplayer, complete campaigns, every bonus combination and special missile 750 normal-sequence flight still need separate validation. No new installer is published at this stage; the next release must remain complete, cumulative and tested from every supported managed version.

## Upstream reference

[Adopted Age of AI revision](https://github.com/Grille/Empire-Earth-Age-of-AI/tree/afa962e82a976a9fc3f081b7f86346406214d182) · [Revision changelog](https://github.com/Grille/Empire-Earth-Age-of-AI/blob/afa962e82a976a9fc3f081b7f86346406214d182/docs/changelog.md).
