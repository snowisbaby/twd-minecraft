scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Carl Grimes: ", "color": "gold"}, {"text": "Check your water. Check it again.", "color": "white"}]
