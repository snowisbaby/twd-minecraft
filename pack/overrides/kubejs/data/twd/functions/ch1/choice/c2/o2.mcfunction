scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 2
tellraw @s {"text": "> Stay at the fire with Tess and Paige", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.paige 20
tellraw @s {"text": "Paige Hale will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.tess 20
tellraw @s {"text": "Tess Hale will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b5
