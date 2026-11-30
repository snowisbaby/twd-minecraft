# beat 3: The Quarry Camp
scoreboard players set @s twd.stage 4
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b3
function twd:ch1/npc/spawn/rick
function twd:ch1/npc/spawn/glenn
function twd:ch1/npc/spawn/shane
function twd:ch1/npc/spawn/lori
function twd:ch1/npc/spawn/carl
function twd:ch1/npc/spawn/dale
function twd:ch1/npc/spawn/carol
function twd:ch1/npc/spawn/sophia
function twd:ch1/npc/spawn/ed
function twd:ch1/npc/spawn/andrea
function twd:ch1/npc/spawn/amy
function twd:ch1/npc/spawn/tdog
function twd:ch1/npc/spawn/morales
function twd:ch1/npc/spawn/jacqui
function twd:ch1/npc/spawn/jim
function twd:ch1/npc/spawn/daryl
execute if score @s twd.ch1c1 matches 2 run function twd:ch1/npc/spawn/merle
function twd:ch1/scene/quarry
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
