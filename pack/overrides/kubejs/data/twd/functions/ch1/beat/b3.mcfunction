# beat 3: The Quarry Camp
scoreboard players set @s twd.stage 4
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b3
function twd:ch1/npc/spawn/cole
function twd:ch1/npc/spawn/danny
function twd:ch1/npc/spawn/wade
function twd:ch1/npc/spawn/nora
function twd:ch1/npc/spawn/eli
function twd:ch1/npc/spawn/walt
function twd:ch1/npc/spawn/ruth
function twd:ch1/npc/spawn/lily
function twd:ch1/npc/spawn/vern
function twd:ch1/npc/spawn/paige
function twd:ch1/npc/spawn/tess
function twd:ch1/npc/spawn/marcus
function twd:ch1/npc/spawn/hector
function twd:ch1/npc/spawn/opal
function twd:ch1/npc/spawn/earl
function twd:ch1/npc/spawn/jesse
execute if score @s twd.ch1c1 matches 2 run function twd:ch1/npc/spawn/boone
function twd:ch1/scene/quarry
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
