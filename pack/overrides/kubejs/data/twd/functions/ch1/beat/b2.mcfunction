# beat 2: Trouble on the Roof
scoreboard players set @s twd.stage 3
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b2
function twd:ch1/scene/rooftop
function twd:ch1/npc/despawn/tdog
function twd:ch1/npc/despawn/andrea
function twd:ch1/npc/despawn/morales
function twd:ch1/npc/despawn/jacqui
function twd:ch1/npc/despawn/glenn
function twd:ch1/npc/despawn/rick
function twd:ch1/site/camp/set_320_40
tellraw @s ["", {"text": "Glenn Rhee: ", "color": "gold"}, {"text": "The camp's up at the quarry, east of the city. I'll see you there. Stay off the main roads.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
