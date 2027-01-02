# Manual updates, rollback and recovery

**English** | [Português (Brasil)](../20-atualizacoes-manuais.md)

## Update flow

Installer 2.1.0 introduces state format 2. Versions are downloaded manually from GitHub releases. There are no background update checks, automatic downloads or silent updates.

To update, close the games, download the new EXE, select the same installation folder and click **Conferir compatibilidade** (check compatibility), then **Instalar / atualizar** (install/update). The window shows the detected managed version and package version. `--action update` requires an existing installation; `--action install` handles either first installation or update.

Migration from release 2.0.0 is supported without uninstalling. Python installers 1.0/1.1 remain separate snapshots and require restoration through their own installer before adopting this flow. A manual installation merely recognized by hashes is not retroactively adopted as though original backups existed.

## Backups and reconstruction

The active record is `.ee-gold-customizations/installation.json`. For each changed file, the installer records its original backup. Updates retain that reference instead of replacing the backup with the preceding version's modified file.

EXE and other patches are reconstructed from those verified originals. SSA resources still come from legitimate game archives. This avoids chains of deltas requiring all intermediate versions. Each future package must still be tested and identify accepted source files; the format does not automatically make other mods or builds compatible.

Before updating, managed files and backups are verified. External EXE, DLL, database, script and audio changes are protected. INI is the planned exception: preferences and comments are retained, while only keys required by the new version or optional profile are adjusted. Personal files, saves and unmanaged components are not removed.

New package files receive backups if they previously existed, or are recorded as new otherwise. A retired file returns to its original if one existed before first installation; otherwise it is removed. The preceding version remains in the transaction copy.

Already-managed games must be updated together, preventing one state record from describing different versions. A previously unmanaged game may be added. Do not move the backup directory or installation during an update: existing records contain absolute paths validated against the state root.

## Rollback and uninstall

**Voltar versão** (rollback) restores files and state from before the last update, including INI preferences from that moment. History permits multiple rollbacks while corresponding copies remain intact. Current files and backups are checked first; subsequent edits are protected.

**Desinstalar** (uninstall) restores files from before the first managed installation, even after several updates. Backups and historical records remain. This differs from going back just one version.

The new engine refuses older packages; use backup rollback to undo an update. Verification uses the installed version's manifest, including after rollback. Package 2.1.0 includes compatibility manifest 2.0.0 to verify an installation restored to that release.

## Interruptions and failures

Before changing anything, a transaction saves file copies, previous state and intended state in `backups/<identifier>/transaction.json`. `pending.json` marks the operation in progress. Completion writes the new state and marks the journal complete before removing that marker.

A write exception immediately attempts restoration. After abrupt process termination, the next operation stops and directs the user to **Recuperar operação** (recover operation). Explicit recovery undoes an incomplete transaction or finalizes the marker for an already-completed one. Neither update nor recovery happens silently.

Before recovery, files must match a recorded before/after identity; different files are protected. Backups are also checked. This was tested with simulated interruptions and failures. It does not eliminate physical storage failures or replace external backups.

## Tests and maintenance

Regression tests use real BSDIFF40 deltas and exercise EXE changes, audio addition/replacement/removal, retirement of components with preexisting originals, INI preferences, format-1 migration, version sequences, rollback, edit protection, damaged backups and interrupted-operation recovery.

Before 2.7.6, release matrices installed previous EXEs on isolated copies, applied the new version, then checked preferences, rollback and restoration of the original files. The reports from those releases record the results.

Sources: `setup/maintenance.py`, `setup/engine.py`, `setup/launcher.py`. Package version comes from `setup/version.py`; the builder derives EXE names and manifests from it. Previous manifests remain in `setup/compatibility`. Corresponding source and licenses accompany each release.

## Complete cumulative releases

Every published release must contain all mod components and support clean installation over compatible vanilla game files. Updates use preserved originals and installed state to apply the complete destination release. They require neither intermediate installers nor separate Age of AI or audio downloads.

Version 2.2.0 supports clean installation and direct updates from 2.0.0 and 2.1.0. The skip test uses both published EXEs: install 2.0.0 in an isolated copy, apply 2.2.0 directly, check preferences, roll back exactly, update again and uninstall to original files. See the [direct-update report](../../reports/windows-setup-skip-2.0-to-2.2-tests.json). The [main test](../../reports/windows-setup-tests.json) covers clean installation, updating from 2.1.0 and native validation.

Starting with 2.7.6, releases use a shorter checklist.

1. Build the full package with the manifests in `setup/compatibility` and the originals needed to reconstruct patches.
2. Run the new EXE on an isolated vanilla installation, check the installed contents and run the regression suite. Routine releases skip reinstalling old EXEs to test every upgrade path.
3. Publish the tested installer with its corresponding source and SHA-256 checksum.

Legacy ZIPs 1.0/1.1 use a different management model and require uninstalling with their original installer. Then install the current EXE directly. Unknown builds and external modifications remain protected by compatibility checks.
