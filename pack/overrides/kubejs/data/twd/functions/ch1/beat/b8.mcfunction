# beat 8: What Comes Next
scoreboard players set @s twd.stage 9
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b8
tellraw @s ["", {"text": "Cole Whitaker: ", "color": "gold"}, {"text": "If anyone has answers, it's the disease center in the city. We leave at first light.", "color": "white"}]
function twd:ch1/npc/despawn_all
function twd:ch1/site/cdc/set_m60_m380
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
