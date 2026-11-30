# beat 7: Goodbyes
scoreboard players set @s twd.stage 8
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b7
function twd:ch1/scene/goodbyes
function twd:ch1/npc/despawn/morales
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
