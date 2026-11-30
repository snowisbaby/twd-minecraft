scoreboard players set #done twd.tmp 0
execute if score #done twd.tmp matches 0 if score @s twd.stage matches 5 run function twd:ch1/choice/c2/present
execute if score @s twd.stage matches 5 run scoreboard players set #done twd.tmp 1
execute if score #done twd.tmp matches 0 run tellraw @s ["", {"text": "Dale Horvath: ", "color": "gold"}, {"text": "Don't wander off alone. That's how it happens.", "color": "white"}]
