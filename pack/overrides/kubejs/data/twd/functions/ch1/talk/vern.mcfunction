scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Vern Halloway: ", "color": "gold"}, {"text": "Save your bullets. Use a blade if you can.", "color": "white"}]
