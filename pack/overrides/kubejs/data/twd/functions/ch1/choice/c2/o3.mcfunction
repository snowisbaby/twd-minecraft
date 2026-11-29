scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 3
tellraw @s {"text": "> Be out on the run with Danny", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.danny 10
tellraw @s {"text": "Danny Cho will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.cole 5
function twd:ch1/beat/b5
