scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Lily Halloway: ", "color": "gold"}, {"text": "If you hear a groan, you're already too close.", "color": "white"}]
