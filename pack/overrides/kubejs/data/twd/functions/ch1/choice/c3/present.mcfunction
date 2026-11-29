tellraw @s ["", {"text": "Halvorsen has sealed the doors. The building will burn in minutes, and not everyone wants to leave.", "color": "gray", "italic": true}]
tellraw @s {"text": "What do you do?", "color": "yellow"}
tellraw @s ["", {"text": "  [2] ", "color": "gold"}, {"text": "Get Paige out", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 32"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
tellraw @s ["", {"text": "  [3] ", "color": "gold"}, {"text": "Talk Opal into leaving", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 33"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
tellraw @s ["", {"text": "  [4] ", "color": "gold"}, {"text": "Break the window and lead the escape", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 34"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
scoreboard players set @s twd.pending 3
scoreboard players enable @s twd.pick
