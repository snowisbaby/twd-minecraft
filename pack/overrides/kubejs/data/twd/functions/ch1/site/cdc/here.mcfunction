execute store result score @s twd.cdc.x run data get entity @s Pos[0]
execute store result score @s twd.cdc.z run data get entity @s Pos[2]
tellraw @s {"text": "Story site cdc set to where you are standing.", "color": "green"}
