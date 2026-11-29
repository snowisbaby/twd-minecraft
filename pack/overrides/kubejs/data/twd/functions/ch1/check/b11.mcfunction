execute store result score @s twd.dx run data get entity @s Pos[0]
execute store result score @s twd.dz run data get entity @s Pos[2]
scoreboard players operation @s twd.dx -= @s twd.cdc.x
scoreboard players operation @s twd.dz -= @s twd.cdc.z
execute if score @s twd.dx matches ..-1 run scoreboard players operation @s twd.dx *= #-1 twd.tmp
execute if score @s twd.dz matches ..-1 run scoreboard players operation @s twd.dz *= #-1 twd.tmp
scoreboard players remove @s twd.timer 1
execute store result bossbar twd:countdown value run scoreboard players get @s twd.timer
scoreboard players set #done twd.tmp 0
execute if score @s twd.dx matches 49.. run function twd:ch1/beat/b11
execute if score #done twd.tmp matches 0 if score @s twd.dz matches 49.. run function twd:ch1/beat/b11
execute if score #done twd.tmp matches 0 if score @s twd.timer matches ..0 run function twd:ch1/check/b11_blast
