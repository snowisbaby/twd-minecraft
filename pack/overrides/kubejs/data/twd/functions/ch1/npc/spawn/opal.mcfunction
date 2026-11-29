# Opal Simms (The city worker who stays behind)
kill @e[tag=twd.npc.opal]
execute at @s positioned ~-2 ~ ~3 positioned over motion_blocking_no_leaves run summon minecraft:villager ~ ~ ~ {CustomName:"{\"text\": \"Opal Simms\"}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Tags:["twd.npc","twd.npc.opal"],VillagerData:{profession:"minecraft:nitwit",level:1,type:"minecraft:plains"}}
execute at @s positioned ~-2 ~ ~3 positioned over motion_blocking_no_leaves run summon minecraft:interaction ~ ~ ~ {width:0.9f,height:2.0f,response:1b,Tags:["twd.npc","twd.npc.opal","twd.talk.opal"]}
