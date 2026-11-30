scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 1
tellraw @s {"text": "> Stand guard", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.shane 10
tellraw @s {"text": "Shane Walsh will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.dale 10
tellraw @s {"text": "Dale Horvath will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b5
