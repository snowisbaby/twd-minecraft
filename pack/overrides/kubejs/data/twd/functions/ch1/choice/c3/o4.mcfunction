scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c3 4
tellraw @s {"text": "> Break the window and lead the escape", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.cole 10
tellraw @s {"text": "Cole Whitaker will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.ruth 5
function twd:ch1/beat/b10
