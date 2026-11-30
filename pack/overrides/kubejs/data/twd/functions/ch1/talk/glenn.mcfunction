scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 if score @s twd.stage matches 1 run function twd:ch1/beat/b1
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Glenn Rhee: ", "color": "gold"}, {"text": "Keep your voice down. They hear everything.", "color": "white"}]
