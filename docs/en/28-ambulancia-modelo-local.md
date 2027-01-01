# Ambulance using the local GTA installation's model

**English** | [Português (Brasil)](../28-ambulancia-modelo-local.md)

This customization uses ambulance geometry from the maintainer's local GTA San Andreas installation. Original GTA files are read without changing that game. Conversion stays separate from New Horizons' original, redistributable assets.

## Appearance and behavior

Body, cab and wheels come from the local model. Collision meshes, low-resolution variants and duplicate damaged parts are excluded from the normal vehicle. Conversion adapts scale, orientation and animation to Empire Earth's CEM format, with 18 idle, movement and destruction frames.

San Andreas lettering and original license plates are removed from vehicle materials. Classic paint uses a red stripe; the Digital-era version uses blue, with an unbranded medical symbol. It remains the same Hospital-produced Ambulance, without an additional purchase option.

New Horizons costs, health, speed and treatment stay unchanged: 500 gold, 800 iron, 600 HP, speed 18 and automatic healing after two stationary seconds within Hospital range. Digital appearance switching remains. Visual conversion adds neither passengers nor attack.

## Local use and distribution

Converted models and derived textures remain in the private workspace/local installation, backed up for rollback. They are excluded from Git and public release assets. The package builder reads original models from `assets/ambulance`, preventing accidental collection of this development computer's optional GTA customization.

Conversion requires files from the local GTA installation. Those assets do not acquire the New Horizons code's GPL license. A future public version with a similar appearance needs original assets or compatible distribution permission.

## Verification

Isolated copies of both games check production, resource deduction, stationary healing, movement suspension, Digital switching and model loading. Engine screenshots check results beyond Blender previews. Local records identify files, hashes, backup and results without including protected models/textures.

To restore an installation that received this stage after the Age of AI update, first roll back the GTA appearance, then the Age of AI update if needed. This keeps each backup's file manifest consistent.
