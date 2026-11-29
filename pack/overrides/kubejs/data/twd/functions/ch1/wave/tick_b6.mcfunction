execute store result bossbar twd:wave value if entity @e[type=minecraft:zombie,tag=twd.wave]
scoreboard players set #done twd.tmp 0
execute unless entity @e[type=minecraft:zombie,tag=twd.wave] run function twd:ch1/beat/b6
execute if score #done twd.tmp matches 0 if score #night twd.tmp matches 0 run function twd:ch1/beat/b6
