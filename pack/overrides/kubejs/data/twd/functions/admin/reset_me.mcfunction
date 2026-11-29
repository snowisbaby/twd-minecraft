kill @e[tag=twd.npc]
kill @e[tag=twd.wave]
bossbar set twd:wave visible false
bossbar set twd:countdown visible false
scoreboard players reset @s twd.ch
advancement revoke @s only twd:ch1/b0
advancement revoke @s only twd:ch1/b1
advancement revoke @s only twd:ch1/b2
advancement revoke @s only twd:ch1/b3
advancement revoke @s only twd:ch1/b4
advancement revoke @s only twd:ch1/b5
advancement revoke @s only twd:ch1/b6
advancement revoke @s only twd:ch1/b7
advancement revoke @s only twd:ch1/b8
advancement revoke @s only twd:ch1/b9
advancement revoke @s only twd:ch1/b10
advancement revoke @s only twd:ch1/b11
advancement revoke @s only twd:ch1/complete
tellraw @s {"text":"Story progress reset. The story starts again next tick.","color":"green"}
