# beat 4: Earn Your Place
scoreboard players set @s twd.stage 5
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b4
tellraw @s ["", {"text": "Shane Walsh: ", "color": "gold"}, {"text": "You pull your weight. Good. Dale wants a word about the night watch.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
