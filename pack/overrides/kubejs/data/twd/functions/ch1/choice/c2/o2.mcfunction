scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 2
tellraw @s {"text": "> Stay at the fire with Amy and Andrea", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.andrea 20
tellraw @s {"text": "Andrea Harrison will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.amy 20
tellraw @s {"text": "Amy Harrison will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b5
