scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c3 2
tellraw @s {"text": "> Get Andrea out", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.andrea 25
tellraw @s {"text": "Andrea Harrison will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.dale 20
tellraw @s {"text": "Dale Horvath will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b10
