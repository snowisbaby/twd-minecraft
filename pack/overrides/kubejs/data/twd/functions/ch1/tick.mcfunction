scoreboard players add @a[scores={twd.ch=1,twd.stage=0}] twd.timer 1
execute as @a[scores={twd.ch=1,twd.stage=0,twd.timer=60..}] at @s run function twd:ch1/beat/b0
execute as @a[scores={twd.ch=1,twd.stage=3}] at @s run function twd:ch1/check/b3
execute if score #night twd.tmp matches 1 as @a[scores={twd.ch=1,twd.stage=6,twd.sub=0}] at @s run function twd:ch1/wave/start_b6
execute as @a[scores={twd.ch=1,twd.stage=6,twd.sub=1}] at @s run function twd:ch1/wave/tick_b6
execute as @a[scores={twd.ch=1,twd.stage=9}] at @s run function twd:ch1/check/b9
execute as @a[scores={twd.ch=1,twd.stage=11}] at @s run function twd:ch1/check/b11
