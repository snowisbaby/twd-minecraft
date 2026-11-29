# Tess Hale (Paige's younger sister)
kill @e[tag=twd.npc.tess]
execute at @s positioned ~1 ~ ~-4 positioned over motion_blocking_no_leaves run summon minecraft:villager ~ ~ ~ {CustomName:"{\"text\": \"Tess Hale\"}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Tags:["twd.npc","twd.npc.tess"],VillagerData:{profession:"minecraft:nitwit",level:1,type:"minecraft:plains"}}
execute at @s positioned ~1 ~ ~-4 positioned over motion_blocking_no_leaves run summon minecraft:interaction ~ ~ ~ {width:0.9f,height:2.0f,response:1b,Tags:["twd.npc","twd.npc.tess","twd.talk.tess"]}
