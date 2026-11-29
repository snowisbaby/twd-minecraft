# beat 9: The Disease Center
scoreboard players set @s twd.stage 10
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b9
function twd:ch1/npc/spawn/lars
function twd:ch1/npc/spawn/opal
function twd:ch1/npc/spawn/cole
function twd:ch1/npc/spawn/wade
function twd:ch1/npc/spawn/paige
function twd:ch1/npc/spawn/walt
function twd:ch1/npc/spawn/ruth
function twd:ch1/npc/spawn/danny
tellraw @s ["", {"text": "Dr. Lars Halvorsen: ", "color": "gold"}, {"text": "You're the first people I've seen in two months. Come in, quickly, before they smell you.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
