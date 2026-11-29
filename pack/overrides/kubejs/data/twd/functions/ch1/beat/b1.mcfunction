# beat 1: Off the Street
scoreboard players set @s twd.stage 2
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b1
function twd:ch1/scene/rescue
function twd:ch1/npc/spawn/boone
function twd:ch1/npc/spawn/marcus
function twd:ch1/npc/spawn/paige
function twd:ch1/npc/spawn/hector
function twd:ch1/npc/spawn/opal
tellraw @s ["", {"text": "Boone Tull: ", "color": "gold"}, {"text": "Well, look what the cat dragged in. Another mouth to feed.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
