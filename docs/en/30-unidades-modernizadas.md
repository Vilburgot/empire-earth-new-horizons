# Modernized original units

**English** | [Português (Brasil)](../30-unidades-modernizadas.md)

New Horizons can improve Empire Earth's own models for on-foot and mounted units. Heads, hands, shoulders and legs become rounder, and textures gain resolution. Faces, clothing, animations and player colors stay those of the original unit. Costs, stats and rules do not change.

![Before, on the left, and after, on the right, through the game camera](../../assets/units/before-after-in-game.png)

## How to use it

Installer 2.7.0 does not do this. The modernized units derive from the game's artwork, which this project does not distribute. Instead, we publish a tool that reads `data.ssa` from your installation and generates the files on your computer. It needs Python 3, numpy and Pillow.

To generate into a `modernized-units` folder for inspection, leaving the game alone:

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold"
```

To generate and install, close the game and add `--apply`. The folder must be the one that contains `Empire Earth` and `Empire Earth - The Art of Conquest`.

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --apply
```

Installation creates a `backup-units-DATE-TIME` folder inside the collection. To return to the previous look, pass that folder name:

```powershell
python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --undo backup-units-DATE-TIME
```

The generated files are for personal use. Do not redistribute them.

## What changes in the files

The tool processes 160 of the 161 `men_*` models in both games and their 212 textures. The median rises from 207 to 1,358 triangles per model. Textures, nearly all 64×64 or 128×128, become 256×256 with sharper edges and light cloth, skin or metal detail.

New triangles follow the curvature already described by the model's normals, in every animation frame. Models with ten levels of detail use the new mesh in the first four and the original in the rest, which the game can pick at a distance.

The game reads loose files in `Data/Models` and `Data/Textures` before those in `data.ssa`. The original archive is not changed. There are 701 files in total, about 600 MB.

## Tests and limits

In an isolated copy, we created 120 of the 122 Empire Earth unit types and 149 of the 151 Art of Conquest types that use these models. All of them loaded and were still present after saving and reopening the game. The x10 Engineer did not appear in the bulk test but did when created alone. The test tool could not create the x10 Richthofen. Reports are available for [Empire Earth](../../reports/unit-modernization/full-ee.json) and [Art of Conquest](../../reports/unit-modernization/full-aoc.json).

In a test with 317 units, 13 of them using refined models, memory rose by about 15 MB. We did not measure frame rate, and we have not tested combat with these units, campaigns or multiplayer. `men_priest_11` uses an older format and keeps its original model. Vehicles, ships, aircraft, animals and buildings are not processed.
