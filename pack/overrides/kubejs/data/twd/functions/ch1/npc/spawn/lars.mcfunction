# Dr. Lars Halvorsen (The last scientist at the disease center)
kill @e[tag=twd.npc.lars]
execute at @s positioned ~4 ~ ~-1 positioned over motion_blocking_no_leaves run summon minecraft:villager ~ ~ ~ {CustomName:"{\"text\": \"Dr. Lars Halvorsen\"}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Tags:["twd.npc","twd.npc.lars"],VillagerData:{profession:"minecraft:nitwit",level:1,type:"minecraft:plains"}}
execute at @s positioned ~4 ~ ~-1 positioned over motion_blocking_no_leaves run summon minecraft:interaction ~ ~ ~ {width:0.9f,height:2.0f,response:1b,Tags:["twd.npc","twd.npc.lars","twd.talk.lars"]}
