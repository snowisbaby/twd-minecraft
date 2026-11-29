scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c3 2
tellraw @s {"text": "> Get Paige out", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.paige 25
tellraw @s {"text": "Paige Hale will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.walt 20
tellraw @s {"text": "Walt Hobbs will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b10
