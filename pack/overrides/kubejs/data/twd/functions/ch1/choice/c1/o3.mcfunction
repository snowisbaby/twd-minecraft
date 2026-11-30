scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 3
tellraw @s {"text": "> Go back for him with T-Dog", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.daryl 20
tellraw @s {"text": "Daryl Dixon will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.tdog 10
tellraw @s {"text": "T-Dog will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.merle 10
tellraw @s {"text": "Merle Dixon will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.rick -5
function twd:ch1/npc/despawn/merle
function twd:ch1/beat/b2
