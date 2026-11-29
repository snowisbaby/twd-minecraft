scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Nora Whitaker: ", "color": "gold"}, {"text": "Keep your voice down. They hear everything.", "color": "white"}]
