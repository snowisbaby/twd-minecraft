scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Carol Peletier: ", "color": "gold"}, {"text": "We're still here. That has to count for something.", "color": "white"}]
