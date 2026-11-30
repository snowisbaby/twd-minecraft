scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c3 3
tellraw @s {"text": "> Talk Jacqui into leaving", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.tdog 10
tellraw @s {"text": "T-Dog will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.jacqui 20
tellraw @s {"text": "Jacqui will remember that.", "color": "dark_aqua", "italic": true}
function twd:ch1/beat/b10
