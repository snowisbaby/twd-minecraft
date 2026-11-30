execute store result score @s twd.cdc.x run data get entity @s Pos[0]
execute store result score @s twd.cdc.z run data get entity @s Pos[2]
scoreboard players add @s twd.cdc.x -60
scoreboard players add @s twd.cdc.z -380
function #twd:map_site/cdc
function twd:ch1/site/cdc/compass
