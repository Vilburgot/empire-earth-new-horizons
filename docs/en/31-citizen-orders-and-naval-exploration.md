# Citizen orders, naval exploration and hero voices

**English** | [Português (Brasil)](../31-citizen-orders-and-naval-exploration.md)

## Citizens

Triple-click a female citizen to select only the female citizens on screen. This makes it easier to send them to a different job without manually removing the men from the selection.

In 2.7.5, the mod checks the unit selected by the game after the click. Earlier builds could try to identify the unit under the mouse while a saved match was being loaded, which could crash Art of Conquest.

**Initiative** lets an idle citizen look for nearby stone, gold or iron to mine. It starts off for female citizens and on for male citizens. Select a citizen and click the round Initiative control to change it. The adjacent **Search Range** control sets how far the citizen looks. Both start at 20% of the map.

If the crew leaves an unfinished foundation, the mod looks for a free citizen who can reach it. It checks within 12 tiles first and gives female citizens priority among candidates in the same distance band. If someone has to travel farther, a message gives the building's map coordinates. An unfinished site may have to wait for a worker to become free or a route to open.

Citizens can defend each other against up to two nearby weak enemies, including priests. They need at least five citizens in reach and at least three per enemy. They keep their gather or build order in the game queue so they can go back to work. A fresh order or **Stop** can replace the queue.

**Rally Idle Citizens** is the flag immediately to the left of the game's idle citizen button. Click the flag to select your idle citizens, then right-click open ground to choose where they meet. Citizens with a job or queued order stay on task. The group uses the game's normal movement and pathfinding. Since 2.7.6, the installer builds the flag's white bevel from the original game texture.

A finished field has room for two farmers. Right-click a field to fill both places or right-click a Granary to spread workers across its fields. Extra citizens remain selected so you can send them somewhere else. Fields under construction still take one builder, and robotic fields continue to work on their own.

## Ships

Use the normal **Explore** command. When an exploring ship stops making progress, it can take a short detour through water it can enter. Ships try different directions and favor unexplored tiles when choosing a waypoint. An armed ship can engage a hostile combat unit within weapon range. The existing Explore order stays in the queue during the detour or fight, and **Stop** still clears it.

**Naval exploration repairs** starts off. Turn it on in Age of AI Config or set `naval_explore_repairs=1` in the `[general]` section of `ageofai/ageofai.ini`. An exploring ship below 35% health heads for a reachable friendly dock. It stays in range of the dock's normal repair until it reaches 80% health, then resumes its Explore order. With the option off, the ship continues exploring at its current health.

Automatic ship recovery, citizen defense and reassignment of unfinished buildings run in single-player.

## Voices

Each hero has five original English selection responses and five order acknowledgements. The lines refer to the hero's setting, goals and tactics, and use synthetic voices. The installer carries the WAV files and their game mappings. Empire Earth uses 1,400 lines across 140 heroes and The Art of Conquest uses 1,500 across 150 heroes. Version 2.7.6 revoices 520 lines with 52 Piper VCTK speakers, one per heroine. The 980 male lines use eSpeak NG. The Piper model uses the CSTR VCTK Corpus (CC BY 4.0). [CSTR VCTK Corpus](https://datashare.ed.ac.uk/handle/10283/3443) · [Piper voice model card](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_GB/vctk/medium/MODEL_CARD).

The setup can start from the supported base game or update a managed installation directly. The voice files and database patches are included in the same EXE.

The Age of AI changes build on New Horizons branch commit `b06a602f`. The release source archive includes the matching Age of AI tree and the installer sources.

## In-game checks

In isolated copies of both games, two citizens gathered food at the same field. In Empire Earth, triple-clicking a female citizen left the two women selected out of four visible citizens. In The Art of Conquest, the rally flag selected three idle citizens while a fourth continued mining. After a priest attacked, the workers who fought went back to the same field.

In a separate match, a second female citizen finished a field after the first builder died. When the only free citizens were farther away, the game showed the replacement's destination and the work still finished. With naval repairs enabled, a war raft returned to a dock and resumed Explore at 176 out of 220 HP. With repairs disabled, the same ship kept its Explore order. In a separate test, twelve ships started on the same tile. The group destroyed a hostile ship and all twelve moved away from their starting positions. The ship that received Stop stayed idle.
