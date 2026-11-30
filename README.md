# After the Turn (working title)

A Minecraft 1.20.1 Forge modpack for CurseForge: a survival story inspired by AMC's The Walking Dead.
You play a survivor who joins a group of original characters. The NPCs talk to you, give you choices,
remember what you did, and a quest book walks you through the story chapter by chapter.

The story comes from the TWD data model (`data/model/`): its events, choice points, options, effects and
scene texts. Every show name is swapped for an original character or place (`data/names.csv`,
`data/terms.csv`) before anything ships, and the build fails if a show name gets through.

## What's here

| Path | What it is |
|---|---|
| `data/model/` | The data model (copied from `twd-model.zip`): events, characters, choices, scenes |
| `data/names.csv` | Show character to original character, with the archetype each one echoes |
| `data/terms.csv` | Show places and groups to original names |
| `data/chapters/ch1.json` | How Chapter 1 plays in Minecraft: beats, triggers, quests, rewards |
| `tools/build.py` | Generates the datapack, quest book and zips from the files above |
| `tools/check.py` | Static checks on what the build generated |
| `tools/mapgen/` | The map generator: builds a private replica of the Season 1 world in a superflat world (`docs/maps/season1.md`) |
| `pack/manifest.json` | CurseForge pack manifest (mods get added in the CurseForge app) |
| `pack/overrides/` | Everything that ships inside the pack: configs, the generated datapack, quests, resource pack |
| `resourcepack/twd_resources/` | The resource pack source |
| `docs/mods.md` | The mod list |
| `docs/how-it-works.md` | How the story engine works and how to write a new chapter |
| `docs/textures.md`, `tools/textures.py`, `skins/` | The original textures and character skins, and the script that draws them |

## Build

```
python3 tools/build.py
python3 tools/check.py
```

This writes `pack/overrides/` and three zips in `dist/`:

- `after-the-turn-0.1.0-curseforge.zip`: import this in the CurseForge app
- `twd_story_datapack.zip`: the story datapack alone (for testing in any 1.20.1 world)
- `twd_resources.zip`: the resource pack alone

## Make the CurseForge pack

1. CurseForge app, Minecraft, **Create Custom Profile**, then **Import** and choose
   `after-the-turn-0.1.0-curseforge.zip`.
2. Open the profile and add the mods in `docs/mods.md` with **Add Content**.
3. Add the shader pack to `shaderpacks/` (see `docs/mods.md`).
4. Play and test. When it's right, use the profile's **Export** to make the zip you upload to CurseForge.

## Quick test without mods

Make a 1.20.1 world with cheats on, copy `dist/twd_story_datapack.zip` into the world's `datapacks/`
folder and run `/reload`. The story starts on its own: chat shows the intro, and NPCs appear next to you.
Without FTB Quests there's no quest book, but the whole story plays through chat. For "Earn Your Place",
run `/function twd:admin/skip_beat`.

Admin commands:

- `/function twd:admin/reset_me` starts the story over
- `/function twd:admin/skip_beat` skips the current step
- `/function twd:admin/site_camp_here` and `site_cdc_here` move a story location to where you stand
  (use them once the camp and disease center are built as real structures)

## Status

Chapter 1 (the quarry, Season 1) is a playable slice. NPCs are placeholder villagers with names until
Easy NPC skins and real structures are in. Chapters 2 to 10 follow the data model's join points.

## Season 1 map

`python3 tools/mapgen/build_map.py` writes `dist/twd_map_datapack.zip`. In a superflat 1.20.1 world with
structures off, add it next to the story datapack and run `/function twd_map:s1/build`. See
`docs/maps/season1.md` for the layout, the sketch and the commands.
