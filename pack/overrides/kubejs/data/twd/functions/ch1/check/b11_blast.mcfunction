particle minecraft:explosion_emitter ~ ~ ~ 2 1 2 0 6
playsound minecraft:entity.generic.explode master @s ~ ~ ~ 1 0.7
effect give @s minecraft:blindness 4 0 true
effect give @s minecraft:slowness 30 1 true
damage @s 1 minecraft:explosion
tellraw @s ["", {"text": "You make it out, but not clean: a fall, a gash and a night of fever.", "color": "gray", "italic": true}]
function twd:ch1/beat/b11
