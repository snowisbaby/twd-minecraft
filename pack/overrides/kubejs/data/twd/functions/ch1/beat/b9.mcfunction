# beat 9: The CDC
scoreboard players set @s twd.stage 10
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b9
function twd:ch1/npc/spawn/jenner
function twd:ch1/npc/spawn/jacqui
function twd:ch1/npc/spawn/rick
function twd:ch1/npc/spawn/shane
function twd:ch1/npc/spawn/andrea
function twd:ch1/npc/spawn/dale
function twd:ch1/npc/spawn/carol
function twd:ch1/npc/spawn/glenn
tellraw @s ["", {"text": "Dr. Edwin Jenner: ", "color": "gold"}, {"text": "You're the first people I've seen in two months. Come in, quickly, before they smell you.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
