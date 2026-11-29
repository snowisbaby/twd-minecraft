# beat 11: Get Out
scoreboard players set @s twd.stage 12
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b11
bossbar set twd:countdown visible false
bossbar set twd:countdown players
function twd:ch1/scene/escape
function twd:ch1/npc/despawn_all
advancement grant @s only twd:ch1/complete
title @s title {"text": "Chapter 1 complete", "color": "dark_red"}
tellraw @s {"text": "The next chapter arrives in a later update.", "color": "dark_gray", "italic": true}
scoreboard players set @s twd.ch 2
scoreboard players set @s twd.stage 0
