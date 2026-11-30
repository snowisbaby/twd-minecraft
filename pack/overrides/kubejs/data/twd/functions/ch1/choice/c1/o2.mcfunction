scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 2
tellraw @s {"text": "> Talk Merle down", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.merle 15
tellraw @s {"text": "Merle Dixon will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.rick 5
scoreboard players add @s twd.t.daryl 10
tellraw @s {"text": "Daryl Dixon will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b2
