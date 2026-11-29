scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 if score @s twd.stage matches 8 run function twd:ch1/beat/b8
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Cole Whitaker: ", "color": "gold"}, {"text": "Check your water. Check it again.", "color": "white"}]
