# beat 5: The Night Watch
scoreboard players set @s twd.stage 6
scoreboard players set @s twd.sub 0
scoreboard players set #done twd.tmp 1
advancement grant @s only twd:ch1/b5
tellraw @s ["", {"text": "Dale Horvath: ", "color": "gold"}, {"text": "Then get ready. They come out of the trees after dark.", "color": "white"}]
tellraw @s {"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"}
