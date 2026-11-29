scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 3
tellraw @s {"text": "> Go back for him with Marcus", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.jesse 20
tellraw @s {"text": "Jesse Tull will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.marcus 10
tellraw @s {"text": "Marcus Bell will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.boone 10
tellraw @s {"text": "Boone Tull will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.cole -5
function twd:ch1/npc/despawn/boone
function twd:ch1/beat/b2
