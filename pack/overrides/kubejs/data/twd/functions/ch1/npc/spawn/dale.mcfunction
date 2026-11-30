# Dale Horvath (The old man on the RV roof)
kill @e[tag=twd.npc.dale]
execute at @s positioned ~-4 ~ ~-1 positioned over motion_blocking_no_leaves run summon minecraft:villager ~ ~ ~ {CustomName:"{\"text\": \"Dale Horvath\"}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Tags:["twd.npc","twd.npc.dale"],VillagerData:{profession:"minecraft:nitwit",level:1,type:"minecraft:plains"}}
execute at @s positioned ~-4 ~ ~-1 positioned over motion_blocking_no_leaves run summon minecraft:interaction ~ ~ ~ {width:0.9f,height:2.0f,response:1b,Tags:["twd.npc","twd.npc.dale","twd.talk.dale"]}
