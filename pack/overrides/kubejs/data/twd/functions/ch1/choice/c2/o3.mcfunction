scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 3
tellraw @s {"text": "> Be out on the run with Glenn", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.glenn 10
tellraw @s {"text": "Glenn Rhee will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.rick 5
function twd:ch1/beat/b5
