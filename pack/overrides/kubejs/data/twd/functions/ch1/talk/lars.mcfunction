scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 if score @s twd.stage matches 10 run function twd:ch1/choice/c3/present
execute if score @s twd.stage matches 10 run scoreboard players set #done twd.tmp 1
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Dr. Lars Halvorsen: ", "color": "gold"}, {"text": "Check your water. Check it again.", "color": "white"}]
