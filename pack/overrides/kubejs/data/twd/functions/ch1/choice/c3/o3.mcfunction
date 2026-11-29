scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c3 3
tellraw @s {"text": "> Talk Opal into leaving", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.marcus 10
tellraw @s {"text": "Marcus Bell will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.opal 20
tellraw @s {"text": "Opal Simms will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b10
