# beat 2: Trouble on the Roof
scoreboard players set @s twd.stage 3
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b2
function twd:ch1/scene/rooftop
function twd:ch1/npc/despawn/marcus
function twd:ch1/npc/despawn/paige
function twd:ch1/npc/despawn/hector
function twd:ch1/npc/despawn/opal
function twd:ch1/npc/despawn/danny
function twd:ch1/npc/despawn/cole
function twd:ch1/site/camp/set_320_40
tellraw @s ["", {"text": "Danny Cho: ", "color": "gold"}, {"text": "The camp's up at the quarry, east of the city. I'll see you there. Stay off the main roads.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
