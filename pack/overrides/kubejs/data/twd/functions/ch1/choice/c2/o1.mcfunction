scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c2 1
tellraw @s {"text": "> Stand guard", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.wade 10
tellraw @s {"text": "Wade Barlow will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.walt 10
tellraw @s {"text": "Walt Hobbs will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b5
