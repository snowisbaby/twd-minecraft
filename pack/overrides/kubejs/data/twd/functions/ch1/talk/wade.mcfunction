scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Wade Barlow: ", "color": "gold"}, {"text": "Get some sleep while it's quiet.", "color": "white"}]
