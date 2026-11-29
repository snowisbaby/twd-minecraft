summon minecraft:item ~ ~1 ~ {PickupDelay:0s,Tags:["twd.newitem"],Item:{id:"minecraft:compass",Count:1b,tag:{LodestoneTracked:0b,LodestoneDimension:"minecraft:overworld",LodestonePos:{X:0,Y:64,Z:0},display:{Name:"{\"text\": \"Compass: the disease center\", \"italic\": false}"}}}}
execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.X int 1 run scoreboard players get @s twd.cdc.x
execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.Z int 1 run scoreboard players get @s twd.cdc.z
execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.Y int 1 run data get entity @s Pos[1]
tag @e[type=item,tag=twd.newitem] remove twd.newitem
tellraw @s ["", {"text": "Head for the disease center at X ", "color": "yellow"}, {"score": {"name": "@s", "objective": "twd.cdc.x"}, "color": "yellow"}, {"text": ", Z ", "color": "yellow"}, {"score": {"name": "@s", "objective": "twd.cdc.z"}, "color": "yellow"}, {"text": ". You've been given a compass that points there.", "color": "gray"}]
