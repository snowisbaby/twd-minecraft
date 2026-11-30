# Carl Grimes (The leader's son)
kill @e[tag=twd.npc.carl]
execute at @s positioned ~-4 ~ ~0 positioned over motion_blocking_no_leaves run summon minecraft:villager ~ ~ ~ {CustomName:"{\"text\": \"Carl Grimes\"}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Tags:["twd.npc","twd.npc.carl"],VillagerData:{profession:"minecraft:nitwit",level:1,type:"minecraft:plains"}}
execute at @s positioned ~-4 ~ ~0 positioned over motion_blocking_no_leaves run summon minecraft:interaction ~ ~ ~ {width:0.9f,height:2.0f,response:1b,Tags:["twd.npc","twd.npc.carl","twd.talk.carl"]}
