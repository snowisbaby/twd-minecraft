# beat 0: Alone in the City
scoreboard players set @s twd.stage 1
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b0
title @s title {"text": "The Quarry", "color": "dark_red"}
title @s subtitle {"text": "Atlanta has fallen. Find the others.", "color": "gray"}
tellraw @s ["", {"text": "You've been alone in Atlanta for days, hiding in an office above a pawn shop and rationing vending machine food. This morning a man in a sheriff's uniform rides down the empty street on a horse, straight toward the biggest crowd of walkers you've ever seen.", "color": "gray", "italic": true}]
function twd:ch1/npc/spawn/glenn
function twd:ch1/npc/spawn/rick
tellraw @s ["", {"text": "Glenn Rhee: ", "color": "gold"}, {"text": "Hey! You, in the doorway! If you want to live, come with me. Now!", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
