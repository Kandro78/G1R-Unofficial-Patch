# G1R Unofficial Patch

Fixes quest and dialogue bugs of Gothic 1 Remake that can block a quest or leave an NPC stuck, and repairs saves in which those bugs already happened. Made by Kandro78 with the help of AI (Claude), on the game's official mod system (AngelScript, game update 1.1 or later).

*This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.*

## Download

Most players should take the mod from one of these pages, which also have the full list of fixes and the changelog:

- Nexus Mods: https://www.nexusmods.com/gothic1remake/mods/700 (the Optional Tweaks are an optional file there)
- Steam Workshop: [G1R Unofficial Patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3833295241) and [Optional Tweaks](https://steamcommunity.com/sharedfiles/filedetails/?id=3837490952)

To install from this repository, copy `Kandro78-G1RUnofficialPatch` (and `Kandro78-G1RUnofficialPatchTweaks` if you want the tweaks) into `G1R\Mods` in your Gothic 1 Remake installation folder, then tick them once in the game's Mod Management UI. After that, start the game as usual.

## What is in here

- `Kandro78-G1RUnofficialPatch`: the patch as it is released. `ScriptPatches` has the changes to the game's scripts as unified diffs, `Script\UnofficialPatch` the patch's own code (save repairs among it), `Story` the corrected text lines.
- `Kandro78-G1RUnofficialPatchTweaks`: the Optional Tweaks, an add-on that closes exploits and changes a few design choices. The patch itself only fixes bugs.
- `tools\fixes.py`: the source of every script patch. Each fix has an id, a one-line description and its edits (game script, old snippet, new snippet).
- `tools\make-patches.py`: writes the `.patch` files from `fixes.py`. Set `GAME_SCRIPT` at its top to your own `G1R\Script` folder. It stops without writing anything when a snippet is not found as often as expected. It leaves `fixes.textdb.yaml` as it is: the text file is built with a helper that reads the game's text cache and is not part of this repository. To correct a text line, change `TEXT_FIXES` in `fixes.py` and say so in the pull request.

The patches only fit the game scripts they were made from. The game skips a patch that no longer fits and shows no message, so after a game update every patch has to be rebuilt and checked.

The in-game self-test is not included: it needs a test driver mod that is not public.

## Reporting bugs and sending fixes

Bug reports are welcome here as issues or on the Nexus page (Posts or Bugs tab). Name the quest, the NPC and what happened. A save from shortly before the bug helps most.

For a fix, open a pull request that changes `tools\fixes.py` (for a game script) or the `.as` files in `Script`. Design and balance changes belong to the Optional Tweaks.

This repository is a snapshot that is updated with each release, without the development history. Accepted pull requests are applied to the working copy by hand and appear here with the next release.

The corrected text lines other than the English ones are AI translations. Corrections from native speakers are welcome.

## Credits

Alkimia Interactive for the official mod system and readable game scripts. Many fixes go back to reports in Shifroval's Russian bug tracker on the Steam forum.

## Licence

MIT for the mod's own code and texts, see `LICENSE.txt`. Gothic 1 Remake and everything derived from its content belong to THQ Nordic GmbH and its licensors (THQ Nordic Modding Policy, section 4.1).
