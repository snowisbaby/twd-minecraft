execute store result score @s twd.camp.x run data get entity @s Pos[0]
execute store result score @s twd.camp.z run data get entity @s Pos[2]
tellraw @s {"text": "Story site camp set to where you are standing.", "color": "green"}
