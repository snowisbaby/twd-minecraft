tellraw @s {"text": "Something is moving in the trees.", "color": "red", "italic": true}
playsound minecraft:entity.zombie.ambient hostile @s ~ ~ ~ 1 0.6
execute positioned ~18 ~ ~0 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~16 ~ ~9 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~9 ~ ~16 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~0 ~ ~18 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~-9 ~ ~16 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~-16 ~ ~9 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~-18 ~ ~0 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~-16 ~ ~-9 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~-9 ~ ~-16 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~0 ~ ~-18 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~9 ~ ~-16 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
execute positioned ~16 ~ ~-9 positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,Tags:["twd.wave"]}
scoreboard players set @s twd.sub 1
bossbar set twd:wave max 12
bossbar set twd:wave players @s
bossbar set twd:wave visible true
