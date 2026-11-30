# How the story engine works

## The pieces

- **Datapack (generated)**: the story state, NPC conversations, choices, scene text, walker waves and
  countdowns. It lives in `pack/overrides/kubejs/data/twd/` so KubeJS loads it in every world.
- **FTB Quests (generated)**: the quest book. Each story beat is a quest. A quest completes when the
  datapack grants its advancement (`twd:ch1/b3` and so on). Gameplay quests (gather and craft) work the
  other way: when the quest is done, its command reward tells the datapack to move on.
- **NPCs**: each one is a named, invulnerable villager with an invisible `interaction` entity on top.
  Right-clicking fires the `twd:talk/<npc>` advancement, which runs that NPC's conversation for the
  current beat. Later, Easy NPC models replace the villagers and the interaction entities stay.

## Player state (scoreboards)

| Objective | Meaning |
|---|---|
| `twd.ch` | current chapter |
| `twd.stage` | the beat the player is waiting on in that chapter |
| `twd.pending` | a choice that's on screen and waiting for a click |
| `twd.pick` | trigger the clickable chat options set |
| `twd.ch1c1` ... | what the player picked at each choice (option number) |
| `twd.t.<npc>` | that character's trust in the player, 0 to 100 (effects.csv trust values x 100) |
| `twd.camp.x`, `twd.camp.z` ... | where each story location is for this player |

## From the data model to Minecraft

| Data model | Minecraft |
|---|---|
| arrivals.csv intro | the opening narration |
| choice_points.csv setup + options.csv | the choice an NPC puts to you, with clickable options; the option's "why" is the hover text |
| effects.csv trust rows | trust scoreboards ("Merle Dixon will remember that.") |
| effects.csv event / survive rows | made deterministic per option with `flags` in the chapter file (`missing:<event>`, `lives:<name>`, `dies:<name>`) |
| scenes.csv | narration after each beat. The build works out which variant fits each combination of earlier choices and writes one line per case |
| outcomes.csv hurt line | what you read if you get caught in a blast or overrun |

Scene conditions the engine understands: `chose`, `arrived`, `missing`, `didnt`, `lives`, `dies`,
`dead`, `side group`. Rows with `as <name>` (playing as a show character) are skipped for now.

## Writing a chapter

Copy `data/chapters/ch1.json`. Each beat has a trigger and a list of things to do.

Triggers:

| Type | Fires when |
|---|---|
| `start` | the chapter starts |
| `talk` | the player right-clicks `npc` |
| `choice` | the player picks an option at `choice` (talking to the choice's giver shows it) |
| `reach` | the player is within `radius` blocks of `site` |
| `ftb` | the quest's item `tasks` are done (FTB command reward) |
| `wave` | after nightfall, `count` walkers attack; ends when they're all down or it's morning |
| `escape` | the player gets `radius` blocks from `site` before the countdown runs out (or gets caught by the blast) |

Actions: `title`, `intro`, `scene:<event>`, `spawn:<show name>`, `despawn:<show name>`, `despawn_all`,
`spawn_if:<flag>:<show name>`, `despawn_unless:<flag>:<show name>`, `say:<show name>:<line>`,
`site:<name>:<dx>:<dz>` (sets a location relative to the player and hands them a compass),
`countdown:<site>:<ticks>:<radius>`, `chapter_complete`.

Characters are written by their short show name in the chapter file, the same way the data model writes
them (`Rick`, `T-Dog`, `Jenner`). Each one needs a row in `data/characters.csv`, which gives the name tag
shown over the NPC (`Rick Grimes`, `Dr. Edwin Jenner`). Scene text, quests and dialogue use the show's
names as they are.

## Known limits of this first version

- Built for single player or one player at a time. The NPCs and walker waves are shared, so two players
  at different points in the story would see each other's NPCs.
- Story locations are placed relative to where the player is, not at built structures. Use the
  `site_*_here` admin commands once the structures exist.
- Trust is tracked and shown, but doesn't change what NPCs do yet.
