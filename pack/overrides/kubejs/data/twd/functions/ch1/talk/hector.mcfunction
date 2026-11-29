scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 if score @s twd.stage matches 7 run function twd:ch1/beat/b7
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Hector Ruiz: ", "color": "gold"}, {"text": "Save your bullets. Use a blade if you can.", "color": "white"}]
