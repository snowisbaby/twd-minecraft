scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 1
tellraw @s {"text": "> Help Cole cuff Boone", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.cole 10
tellraw @s {"text": "Cole Whitaker will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.marcus 5
scoreboard players add @s twd.t.boone -30
tellraw @s {"text": "Boone Tull won't forget that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.jesse -15
tellraw @s {"text": "Jesse Tull won't forget that.", "color": "dark_aqua", "italic": true}
function twd:ch1/npc/despawn/boone
function twd:ch1/beat/b2
