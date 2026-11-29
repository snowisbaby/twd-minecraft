# TWD influence model

A causal model of AMC's *The Walking Dead* (seasons 1-11): 131 key events, 83 characters.

- `twd/data.py`: the approved event and character datasets, with sources (Wikipedia season pages) and recall flags.
- `twd/check.py`: consistency checks (names, appearance windows, causal order). Run `python3 -m twd.check`.
- `twd/model.py`: likelihood, significance, counterfactual ("what if") and timing engine. The docstring has the formulas.
- `twd/export.py`: writes the datasets as CSVs (`build/events.csv`, `build/characters.csv` and the rest).
- `twd/export_results.py`: runs the model and builds the interactive results page (`build/twd-influence-model.html`) and `build/results.json`.

Rebuild everything: `python3 -m twd.export && python3 -m twd.export_results` (Python 3, no dependencies).
The browser page re-implements `simulate()` in JavaScript; it matches the Python engine to within 0.0001.

## Survival and plot armor

- `twd/survival.py`: for each life-or-death event, everyone present with their chance of surviving and the split between their own actions, others' actions and chance (judgment values, approved).
- `twd/plot_armor.py`: replays the series on those odds ("without plot armor") and measures how much of the story survives. `python3 -m twd.plot_armor 0.5` runs it at 50% armor.

## Contents

- `build/twd-influence-model.html`: the interactive model (open in any browser, no install).
- `build/*.csv`, `build/*.json`: the datasets and model results as spreadsheets and data.
- `docs/if-hershel-survives.md`: the "Hershel survives the prison attack" story.
- `twd/`: the Python source. Rebuild with `python3 -m twd.export && python3 -m twd.export_results` (Python 3, no extra packages).

## Influence on choices

- `twd/influences.py`: who influenced each character's choice in each event, with strengths. These are used by the model: removing an influencer weakens the choices they shaped.
- `twd/motives.py`, `twd/drivers.py`: the 14 other driver types, with every choice split into shares that add up to 1.
- `twd/greatest.py`: each character's greatest influences (people, other factors, both).

## Added character-development events (draft, awaiting approval)

Nine events fill gaps in character arcs: Andrea stays in Woodbury (S3E5), Glenn spares Nicholas (S5E16), the dumpster (S6E3), Carol leaves Alexandria (S6E14), Maggie hangs Gregory (S9E1), Maggie leaves the Hilltop (S9E5), Judith brings in Magna's group (S9E6), Dante kills Siddiq (S10E7), and Negan joins the Whisperers (S10E9). New characters: Nicholas, Dante, Magna. Yumiko's first episode is corrected to S9E6. Each new event has causes, influence links, motives, drivers and (where lives were at stake) survival rows, and is wired into later events as a cause. The Kingdom's cause is now Carol leaving rather than the outpost attack directly.

Second batch: Morgan's backstory (S6E4), Morgan keeps the Wolf prisoner (S6E8), the Whisperers come to the Hilltop (S9E11), the Kingdom's decline (S9E11), Lydia leaves the Whisperers with Henry (S9E13), the Whisperer border (S10E1), Carol and Alpha's cave (S10E8), Maggie comes home (S10E17), Daryl and Leah's backstory (S10E18), the journey to Meridian (S11E2), and the Reapers' ambush (S11E4). New character: Eastman. Leah's first episode is now S10E18.

Third batch: after the prison (S4E9-E16: Carl alone, Michonne's "After", Glenn and Tara, Rick hides from the Claimers, Daryl and Beth, Beth taken, Daryl joins the Claimers, Maggie's signs, Rick kills Joe) and the Commonwealth arc (S11E11-E24: Eugene meets Max, Lance's deals, Sebastian's death, Pamela's takeover, Lance killed, Outpost 22, Eugene's trial, Pamela lets the herd in, Negan and Maggie come to terms). New characters: Joe, Max, Lance, Sebastian, Annie. Beth's death now requires Beth being taken; Judith's shooting moved out of commonwealth_falls into pamela_herd.

Denise's death (S6E14) added: Dwight's crossbow, feeding Carol leaving and Tara's choice to reveal Oceanside.
Sherry added (S6E6 to S7E7): influences Dwight in Daryl's captivity, Denise's death and his defection; small weight on Daryl's captivity.
Sherry frees Daryl (S7E7) added; it feeds the resistance and Dwight's defection.

## Who dies next (forecaster)

`twd/forecast.py` predicts, for each character in each season they are on the show, the chance they die that season. It uses only what happened before the season starts: whether they are new, the close calls they survived and how close those were, whether the people who saved them are dead or gone, how much their choices were driven by revenge, grief or mental state, how much their choices matter, and whether they are fighting Rick's people. It is a regularised logistic regression. Backtest: fitted on seasons 1-8 and tested on seasons 9-11. Results are on the "Who dies next" tab of the model page and in `build/forecast.csv`.

## Turning points and fragility

`twd/turning.py` scores every real choice (not ones the situation forced) for how much it looks like a character turning: switching sides, breaking a vow, becoming someone new. It learns from a hand-made list of known turns (`TURNS`) in seasons 1-6 and is tested on seasons 7-11. It also checks whether a character's choices drift before a turn (they don't). Output: `build/turning_points.csv` and the Turning points tab.

`twd/fragility.py` finds, for every episode, the single change (an event in that episode never happens, or a character dies at its start) that would rewrite the most of the story from there on, run through the What if engine. Output: `build/fragility.csv` and the Fragility tab.

## Season 12 setup: The Ones Who Live (separate dataset)

`twd/towl.py` holds the spin-off as its own dataset. It is not imported by the influence model.
It has 9 events, 12 characters, who influenced whom, and how the spin-off changed Rick and Michonne
(`CHANGES`). It also sets the Season 12 roster with the spin-offs as canon: Maggie, Negan, Annie
and Daryl are out, Carol leaves mid-season (after episode 8), and Rick and Michonne arrive in the final episode.
Run `python3 -m twd.towl` to check it and write `build/towl_*.csv` and `build/season12_roster.csv`.
All weights and change scores are drafts.

## Season 12 simulator

`twd/season12.py` plays out a hypothetical 16-episode Season 12 (after the epilogue, about 7.5
months, no time jump) thousands of times. It uses the Season 12 roster from `towl.py`: Carol leaves
after episode 8, and Rick and Michonne come home in episode 16.
- 15 story beats, each with a window of episodes, a draft chance, beats it needs or that raise it,
  and a danger multiplier for the people caught up in it. A beat is likelier (x0.7 to x1.4) when the
  character at its centre usually acts on that driver in the main model.
- Per-episode death chances are calibrated so that, with default settings, each person's season
  risk matches the forecaster. Beats multiply that risk, and losing your main influence (from Who
  influences whom) raises it by x1.5 for the rest of the season.
- On the page (Season 12 tab) you can switch beats on or off, leave someone out, and play one
  sample season at a time. Results are in `build/season12_results.csv`.
All beats and numbers are drafts.

## Game prototype (seasons 1-2), step 1: data

`twd/game.py` holds the drafted data for the "insert yourself into the show" game: 6 choice points
with 19 options, what each option changes (an event's chance, someone's survival odds, trust in
you, your own survival), 5 backgrounds, pickable traits and starting trust. `model.simulate` now
takes `scale={event: multiplier}` so a choice's effect runs through the model like a What if.
Run `python3 -m twd.game` to check it and write `build/game_*.csv`, including what each option
ripples into. All numbers are drafts.

## Game prototype, step 2: rules and scenes

`twd/game.py` now has the rules Emma chose: plot armor for you (your chance of dying in a scene is
halved, and the first time you'd still die you're hurt instead), and show characters can only die
where they survived on the show when your choices cut their odds to half or less. Characters who
died on the show die again unless your choices improved their odds. `twd/game_scenes.py` holds the
scene text: 19 events, 47 versions, close calls and deaths by scene type, and the opening and ending.
The final version should let the player choose when and how they join the show.

## Game prototype, step 3: the game page

`python3 -m twd.game_export` builds `build/twd-game.html` ("Join the Group") from
`twd/game_template.html`, the event data up to S2E13 and the scenes. You make a character (name,
background, three traits), then the page plays the model forward event by event. Each event's
chance is its model chance re-weighted by what actually happened in your run, so your choices keep
rippling. Tested with 5,000 simulated players: picking the show's choices reproduces the show
exactly, about 87% of runs reach the end, and every option is reachable.
A choice is only asked when its setup happened in your run (no CDC choice if the group never
reaches the CDC, no school choice if Carl was never shot); options that name someone dead are hidden. Trust is shown but does
not yet change what other characters do.

## Full game, engine work (October 28, 2026)

The plan for the full game is the "Full game plan" tab in the game doc: ten join points (decided with
Emma), enemy-side starts allowed, and no spin-offs. Engine changes so far:

- **Content in spreadsheets.** Choices, options, effects, scenes, outcomes, backgrounds, join points and
  arrivals now live in `content/game/*.csv`; `twd/game_content.py` loads them (its docstring explains
  every column and the scene-condition syntax). The move was checked to reproduce the old data exactly.
- **Join points.** You pick when you join and how you arrive. Built so far: the quarry (on the supply
  run, already at the camp, or arriving with Rick) and Hershel's farm (living there, or found on the
  highway). Everything before your start happens as on the show. Your arrival sets your starting trust and
  intro, can hide choices you weren't there for (`not_for`), and can unlock its own scene text (`arrived`).
  The other eight join points show as "coming with Season N".
- **Trust that matters.** An option can lean on a character (`leans_on`). Its effects are multiplied by
  0.6 + that character's trust (kept between 0.6 and 1.5), so at trust 0.4 it works as written.
- **Saving.** A run is saved in the browser as its character, random seed and picks, and replays exactly.

- **A farm-only choice.** If you've been living on Hershel's farm, you choose what to do about the barn:
  keep Hershel's secret, tell Rick, or find Sophia among the walkers and tell Carol (`only_for` in
  choice_points.csv limits a choice to some arrivals).
- **Scene fix.** A scene version that names "missing" is for when the event didn't happen, and every other
  version is for when it did. Before, versions like "talked Merle down and he wasn't cuffed" never showed.

Still to come with Season 3: drift rules (someone stands in when a needed character is dead) and the first
enemy-side start (Woodbury).

## Season 3 (approved by Emma, October 28, 2026)

The game now runs to the end of Season 3 (`LAST_SEASON` in game.py). New in the data: the prison join
point (inmates, on the road with Michonne and Andrea, or a Woodbury resident), ten Season 3 choice points
and 70 new scene versions. New in the engine:

- **Sides.** You start with the group or on another side (inmates, road, Woodbury). You only get the
  choices for your side (`for_side`), you're only in a scene by default when it's on your side
  (`scene_types.csv`), and `side` effects switch you over. Survivors of a side join the group after the
  scene named in `side_joins_group_after` (the inmates after Tomas, Woodbury after the massacre). Scenes
  from the other side are marked "Elsewhere".
- **Stand-ins** (`stand_ins.csv`). When an event leans on a dead character, a living stand-in counts as
  present at their strength. With Rick dead, Shane leading raises the prison's chance from 30% to 79% of
  the show's.
- **The leader's name.** `{leader}` in any scene, setup or option text becomes Rick, or his first living
  stand-in.
- Several choices can share an event (for different arrivals or sides).

Tested with 3,000 simulated players for each of the eight ways to arrive: following the show reproduces the
show for every arrival, no choice appears without its setup or for the wrong side, every one of the 52
options is reachable, and every Woodbury survivor ends up with the group.

## Season 4 (approved by Emma, October 29, 2026)

Season 4 (the prison and the road to Terminus) and join points 4 and 5 are built. Data approved 2026-10-29,
scenes approved 2026-10-29. 16 new choice points (49 options), 120 scene texts, five new arrivals (found alone,
the Woodbury bus, the Governor's camp, Abraham's mission, the Claimers).

Engine changes:
- Turning points (scene_types.csv, turning_point = yes): the farm falling, the prison, the prison falling and Terminus happen in
  every run, even if the person who drives them is dead or what led up to them never happened (Emma's drift
  decision). The prison falling has a version for when the Governor is already dead (a herd brings the fences down).
- Parties: a scene can belong to several sides, a choice can be for several sides, and side_joins can move one
  side into another ("glenn>maggie"), so the five parties after the prison falls merge on the way to Terminus.
- The scene condition "dead X" now means X died before this scene ("dies X" is for this one).
- Leaving with Carol (exile, or hanging back at Terminus) puts you on Carol's side; you rejoin with her in Season 5.

Tests (3,000 simulated runs per arrival, all 13 arrivals): following the show reproduces the show for every
arrival, every Season 4 option is reachable, no scene is missing its text or leaves a placeholder, the prison
falls and Terminus happens in every finished run, and with the Governor killed in Season 3 the prison still falls
(herd version). No layout overflow at 390 or 1280 and no JS errors.

## Backgrounds (approved by Emma, October 29, 2026)

Twelve backgrounds (content/game/backgrounds.csv): Nurse or medic, Hunter, Police officer (was Police or
military), Military or soldier, Mechanic or builder, Student, Farmer, Teacher, Ex-con, Delivery driver, Pastor,
Musician. Who you start close to depends on the era you join in (close_s1_2, close_s3, close_s4); you know them
from before, even if they appear later. A background can give trust to particular people (trust), lower trust
with everyone (Ex-con, trust_all -0.1), add survival in a particular scene (bonus by event id, e.g. terminus),
or make conviction options earn more trust (Pastor, conviction_trust 1.5). When a background fits your arrival
(fits), the people you arrive close to start FIT_TRUST (+10) higher. Old saves with "Police or military" load as
Police officer. Tested: every background with every arrival (300 runs each), no trust out of range, no errors.

## Season 5 (approved by Emma, October 29, 2026)

Season 5 (Terminus to Alexandria) and join points 6 and 7 are built: 14 choice points, 39 options, 86 scene
texts, five new arrivals (Gabriel's church, Grady Memorial, an Alexandria resident, recruited by Aaron, following
the trail with Morgan). New turning points: the escape from Terminus and Alexandria. Sides from Season 4 come
back: Carol's side joins the group after the escape, Grady's after the trade; the church, Alexandria and the road
join after their scenes. New stand-in Carol -> Tyreese. Backgrounds gained a fifth era (close_s5, join points 6-7).

Engine fix: like the model, a character who dies in the episode the show kills them in still counts as present for
the rest of that episode (Beth for Noah joining right after the trade). Without it, following the show skipped
Noah joining and Tyreese's death.

Tests (3,000 simulated runs per arrival, all 18 arrivals): following the show reproduces the show, every Season 4
and 5 option is reachable, no scene text is missing or leaves a placeholder, the turning points happen in every
finished run, and every finished run ends with the group. Choice-text audit: no option offered when its setup
didn't happen. No layout overflow or JS errors.

## Play as a show character (draft, November 10, 2026)

On the start screen, "Who you play" now offers Carol Peletier and Daryl Dixon next to your own survivor. Emma
picked the characters who last the whole show and asked to start with these two. Choices that matter if other
characters live longer come later.

- **Content.** 14 choice points for Carol and 16 for Daryl (90 options, 143 scene texts). They live in the usual
  spreadsheets: `choice_points.csv` has two new columns, `play_as` (whose choice it is) and `show_if` (only ask it
  when this holds). `play_as.csv` holds each character's start, fixed traits, starting trust, intro and ending.
  The first option of every play-as choice is what the character did on the show and doesn't change any event. The
  full list, with effects, is in `docs/play-as-choices.md`.
- **Rules** (game.py, "Playing as a show character"). Traits are fixed to the character's three biggest pickable
  drivers in the model: Carol is protecting others, revenge and conviction, and Daryl is protecting others,
  revenge and duty. They follow the show-character survival rule (HALVED). A "you" effect on a scene they weren't
  in on the show is always rolled. Plot armor and the one close call still apply. Sides and your own survivor's
  choices don't apply. The new scene condition `as <name>` (or `as any`) rewrites show text that addressed your
  own survivor.
- **Tests** (1,000 to 2,000 simulated runs each). Picking the show's choice every time reproduces the show for both
  characters. Every option is reachable, with no errors, no leftover placeholders and no choice scene without text.
  Your own survivor's runs are identical to the previous page for every arrival. There's no layout overflow at 390
  or 1280 and no JS errors. With random picks, about 66% of Carol's runs reach the end (about a third end at
  Terminus when she walks away with Judith and Tyreese) and about 85% of Daryl's do.

## Character arcs

`twd/arcs.py` follows what drives each character from their first choice to their last and finds their arcs:
stretches where revenge, grief and breakdown, self-preservation, power or principles take over from their usual
self (protecting their people is the resting state, so it is not counted as an arc). For each arc it gives when it
started, when it peaked, when it first looked over, and when it actually concluded. Arcs often come back in phases,
so the actual conclusion is taken after the last phase: the first turning point (from `turning.py`) within the next
four choices where the theme is gone, or else the first choice without it. It also compares each character's
drivers in their first and last three choices, season by season, and labels the overall shape (redemption, fall,
shift, steady). Uses only existing data. Output: `build/arcs.csv`, `build/driver_shift.csv` and the Character arcs
tab. `python3 -m twd.arcs` prints a summary. Thresholds are in the module docstring.

Carol's Sophia and T-Dog drivers (draft, from Emma, November 15, 2026): new event Carol secretly teaches the prison
children to fight (S4E1, `carol_teaches`), with Sophia (0.5) and T-Dog (0.3) as influences and grief as a driver; it
feeds the grove (Lizzie was her pupil). T-Dog added as an influence on the prison flu killings (0.2) and Sophia on the
grove (0.2); grief added to Carol's drivers in both. Carol's grief arc now starts in S4E1 and runs in three phases
(Sophia and T-Dog, then Lizzie and Mika, then Henry), concluding at S10E12. The game has the new scene's show text.

Carl's character-development choices (draft, from Emma's list, November 15, 2026): two new events, Carl sneaks outside
the walls with Enid (S5E15, `carl_enid_outside`) and Carl covers for Ron after Ron tries to kill him (S6E8,
`carl_covers_ron`, which feeds the herd breach). Carl added as an actor to four existing events: meeting Gabriel (S5E2,
pushes Rick to help), the Wolves (S6E2, guards Judith and pulls Ron in), the lineup (S7E1, "just do it") and Negan
taking the guns (S7E4, pulls a gun on a Savior). Left out: the screaming stranger (S4E16, no consequence), walking into
the herd (S6E9, Rick's plan) and S7E5/S7E7 (already the Sanctuary event). Carl now has 13 counted choices and a
two-phase principles (mercy) arc, S4E1-S5E2 and S6E8-S8E16, that ends with his death.

East (S6E15, draft from Emma's link, November 15, 2026): Carol kills a Savior patrol (`carol_kills_patrol`) and Daryl
hunts Dwight to avenge Denise, with Rosita, Glenn and Michonne captured and Daryl shot (`daryl_hunts_dwight`, which feeds
the lineup). Carl's S6E8 event checked against the episode pages: Ron pulls a gun on Carl, Carl knocks it away, covers for him
with Rick, then takes his gun at gunpoint.

Morgan's repeating arc (draft, from Emma's list, November 15, 2026): six new events. Morgan stays behind and can't
shoot Jenny (S1E1), kills Roman to save Carol (S6E16, added to the known turns), kills without mercy at a Savior
compound and tries to execute prisoners (S8E2), kills Jared in the breakout (S8E13), massacres the escaped prisoners
with Rick (S8E14), and leaves to live alone (S8E16). "Here's Not Here" and sparing the Wolf were already in the data
(`morgan_backstory`, `morgan_wolf`). The arc detector now treats a first phase that ends in a long silence as looking
over at its own last choice. Morgan's grief and breakdown arc runs in three phases (S1E1, S6E4, S7E13-S8E16) and is
still running when he leaves the show.

Morgan's clear arc (approved list, November 15, 2026): Morgan opens fire on Rick and refuses to come back with him
(S3E12, `morgan_clear`), spares the Wolves and follows Rick's trail to Alexandria (S5E16, `morgan_conquer`), and kills
anyone who comes near his camp (S6E4 flashback, `morgan_clearing`). The Eastman event is now centred on Morgan choosing
to stay in the unlocked cell (drivers conviction 2, mental state 1). Flashbacks are placed at their airing.

Carol, Seasons 7-9 (draft, from Emma's list, November 15, 2026): six new events. Carol clears the Savior compound and
takes out the guns before going back for Ezekiel (S8E4), tries to keep Henry out of the war (S8E6), searches for Henry
instead of hunting the prisoners (S8E14), accepts Ezekiel's proposal (S9E2), burns Jed's Saviors alive (S9E6), and
takes Henry to the Hilltop with Daryl (S9E7, which feeds Lydia's capture). Carol added to the Battle of Alexandria
(S7E16), Henry's revenge added to the prisoner breakout (S8E13). Already in the data: S7E13 (`kingdom_joins`) and
S9E11 (`kingdom_decline`). Left out: S8E16 standing down and S9E3 mediating (no consequence in the data).

Michonne, Seasons 7-9 (draft, from Emma's list, November 15, 2026): four new events. Michonne sees Negan's army and
kills Isabelle (S7E8, feeds Rick's decision to fight), finds guns at the carnival with Rick (S7E12, feeds the Battle of
Alexandria), destroys the Saviors' sound truck with Rosita (S8E6), and writes the charter and faces Negan in his cell
(S9E4, feeds letting Magna's group in). Michonne added to the Battle of Alexandria (S7E16), Carl's death (S8E9),
sparing Negan (S8E16, Carl's wish) and Rick's bridge (S9E5); her drivers when Magna arrives (S9E6) changed to protecting
others 2, fear 1.

Eugene, Seasons 5-10 (draft, from Emma's list, November 15, 2026): six new events. The warehouse run, where Eugene
carries Tara out and Nicholas leaves Noah to die (S5E14, feeds Glenn sparing Nicholas); the bullet factory plan and
biting Dwight (S6E14); the RV decoy (S6E16); making Rosita's bullet (S7E7, feeds S7E8); singing to Stephanie and setting
the meeting (S10E11); and the trip to meet her, trusting Princess (S10E15). Folded in: the bus sabotage (S5E5), his
confession to save Tara (S7E8), the water tower (S9E6), the whispering warning (S9E8), keeping the radio secret (S10E6),
joining the fight (S6E9) and pushing on to the railyard (S10E16). Left out: S9E11 stepping aside for Gabriel.

## Maggie, Seasons 5-10 (draft, November 15, 2026)

New events: `dc_mission` (S5E3), `maggie_deanna` (S5E12, recall), `maggie_turns_back` (S6E5), `maggie_carol_captured` (S6E12/13), `maggie_spares_negan` (S9E5).
Folded into existing events: burning the photo (`maggie_meets_abraham`), vetting Aaron while grieving Beth (`alexandria`), vouching for Rick and talking Sasha down from Gabriel (`pete_executed`), returning with Elijah to save Gabriel after Carol's letters (`whisperers_defeated`), and holding back from Negan, finding Hershel and moving to Alexandria (`maggie_returns`).
Skipped: protecting Deanna in S6E2 (too small a choice) and the reaction to the bridge in S9E5.

## Judith depends on Shane and Lori (November 15, 2026)

`BORN_OF` in `data.py` lists characters whose existence depends on an earlier event. Judith depends on `shane_lori` at 0.9, because the show all but confirms she is Shane and Lori's biological child. If Shane and Lori never get together, Judith exists with a 10% chance. This works in the model (`model.py` presence), on the results page's what-if tools, and in the game, where a run in which `shane_lori` fails draws once to decide whether Judith is ever born. Unlike a missing cause, this doesn't fade back over time.
Effect: preventing `shane_lori` now cuts `judith_magna` by 98% and `pamela_herd` by 45%. Before, it barely touched them.

## Lori's death and Richonne (November 15, 2026)

`HINGES` in `data.py` lists events that depend on someone existing, or on an earlier event having happened, without a causal link fading over time. It's applied in the model, the results page and the game, and `twd.check` validates it.
- `lori_dies` hinges on Judith at 0.6: without the pregnancy Lori likely doesn't die this way, though the breach and T-Dog's death don't depend on it.
- `richonne` hinges on `lori_dies` at 0.7: if Lori lived, Rick is still married. This replaces the old 0.3 cause.
- `judith_magna` no longer *requires* `lori_dies`. That was a stand-in for Judith being born, and `BORN_OF` now handles it directly.
Effect: preventing `shane_lori` now cuts `lori_dies` by 55% and `richonne` by 39%. Preventing `lori_dies` cuts `richonne` by 70%.

## Gabriel, Seasons 5-10 (draft, November 15, 2026)

New events: `gabriel_confesses` (S5E3), `gabriel_flees_church` (S5E7, recall), `gabriel_burns_collar` (S5E10, recall), `gabriel_warns_deanna` (S5E14), `gabriel_gate` (S5E16), `gabriel_boat` (S7E9, feeds `scavenger_deal`), `gabriel_saves_gregory` (S8E1) and `gabriel_negan_confess` (S8E5).
Folded into existing events: leaving the church (`gabriel_met`), hiding Judith and rallying the town (`herd_invades`), his first kill on the outpost raid (`hilltop_deal`), and trusting Dante before killing him (`siddiq_killed`). The open gate now feeds `pete_executed`.
Skipped: S9 council leadership and Rosita (a status, not a choice), and sheltering Lydia in S9E15 (Wikipedia has her moving to Alexandria with Carol and Daryl in S9E16, with no council decision).

## Arc explanations (November 15, 2026)

`twd/arc_notes.py` holds a written explanation for each of the 57 detected arcs, keyed by character and arc. Each note records the phase spans it was written for. If new data shifts an arc, `twd.export_results` prints "arc note stale" and the page flags the note as possibly out of date. A new arc without a note prints "arc note missing".
The notes appear under "What happens" in the Character arcs tab, in an `explanation` column of `build/arcs.csv`, and in `build/arc_explanations.md`.

## More choices for short characters (draft, November 16, 2026)

New events: `tyreese_confronts_rick` (S4E3, recall), `tara_leaves_governor` (S4E8, recall), `sasha_hunts_walkers` (S5E15, recall), `sasha_abraham_herd` (S6E6), `dwight_robs_daryl` (S6E6), `jesus_steals_truck` (S6E10), `tara_swears` (S7E6), `jesus_morgan_fight` (S8E6, recall), `dwight_exiled` (S8E16, recall), `lydia_truth` (S9E10) and `lydia_mob` (S10E4).
Folded into existing events: Tyreese forgiving Carol (`the_grove`, now weight 0.5), Tyreese sparing Martin (`terminus_escape`), Aaron and the Wolves (`wolves`), and Rosita rescuing Coco (`commonwealth_falls`).
Sasha, Tyreese, Tara and Lydia now have the 5 choices that arcs need, and Abraham gains arcs too. Eleven new arc notes were added, and the notes for Rick (principles), Daryl (principles) and Dwight (self-preservation) were updated for their shifted spans.
