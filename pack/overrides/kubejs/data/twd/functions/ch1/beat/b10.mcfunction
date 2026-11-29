# beat 10: The Countdown
scoreboard players set @s twd.stage 11
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b10
scoreboard players set @s twd.timer 3600
bossbar set twd:countdown max 3600
bossbar set twd:countdown players @s
bossbar set twd:countdown visible true
tellraw @s ["", {"text": "Dr. Lars Halvorsen: ", "color": "gold"}, {"text": "The building will burn itself clean. You have three minutes. I'm sorry.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
