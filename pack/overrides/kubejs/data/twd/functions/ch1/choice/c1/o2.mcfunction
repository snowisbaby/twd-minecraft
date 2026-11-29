scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 2
tellraw @s {"text": "> Talk Boone down", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.boone 15
tellraw @s {"text": "Boone Tull will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.cole 5
scoreboard players add @s twd.t.jesse 10
tellraw @s {"text": "Jesse Tull will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b2
