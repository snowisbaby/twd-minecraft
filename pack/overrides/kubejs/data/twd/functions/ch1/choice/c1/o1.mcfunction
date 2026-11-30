scoreboard players set @s twd.pending 0
scoreboard players set @s twd.ch1c1 1
tellraw @s {"text": "> Help Rick cuff Merle", "color": "dark_gray", "italic": true}
scoreboard players add @s twd.t.rick 10
tellraw @s {"text": "Rick Grimes will remember that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.tdog 5
scoreboard players add @s twd.t.merle -30
tellraw @s {"text": "Merle Dixon won't forget that.", "color": "dark_aqua", "italic": true}
scoreboard players add @s twd.t.daryl -15
tellraw @s {"text": "Daryl Dixon won't forget that.", "color": "dark_aqua", "italic": true}
function twd:ch1/npc/despawn/merle
function twd:ch1/beat/b2
