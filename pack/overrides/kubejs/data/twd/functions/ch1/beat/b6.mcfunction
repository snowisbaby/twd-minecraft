# beat 6: The Night They Came
scoreboard players set @s twd.stage 7
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b6
bossbar set twd:wave visible false
bossbar set twd:wave players
function twd:ch1/scene/attack
function twd:ch1/npc/despawn/vern
scoreboard players set #flag twd.tmp 0
execute if score @s twd.ch1c2 matches 1 run scoreboard players set #flag twd.tmp 1
execute if score #flag twd.tmp matches 0 run function twd:ch1/npc/despawn/tess
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
