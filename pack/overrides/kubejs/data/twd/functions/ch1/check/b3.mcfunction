execute store result score @s twd.dx run data get entity @s Pos[0]
execute store result score @s twd.dz run data get entity @s Pos[2]
scoreboard players operation @s twd.dx -= @s twd.camp.x
scoreboard players operation @s twd.dz -= @s twd.camp.z
execute if score @s twd.dx matches ..-1 run scoreboard players operation @s twd.dx *= #-1 twd.tmp
execute if score @s twd.dz matches ..-1 run scoreboard players operation @s twd.dz *= #-1 twd.tmp
execute if score @s twd.dx matches ..24 if score @s twd.dz matches ..24 run function twd:ch1/beat/b3
