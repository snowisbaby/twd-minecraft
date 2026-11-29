execute store result score #time twd.tmp run time query daytime
scoreboard players set #night twd.tmp 0
execute if score #time twd.tmp matches 13000..22999 run scoreboard players set #night twd.tmp 1
execute as @a unless score @s twd.ch matches 1.. run function twd:player/init
execute as @a[scores={twd.pick=1..}] run function twd:player/pick
function twd:ch1/tick
