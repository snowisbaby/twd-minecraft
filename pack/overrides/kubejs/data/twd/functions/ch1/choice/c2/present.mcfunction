tellraw @s ["", {"text": "Most of the group is around the fire. Tess has gone to the RV. The Atlanta party is on its way back.", "color": "gray", "italic": true}]
tellraw @s {"text": "What do you do?", "color": "yellow"}
tellraw @s ["", {"text": "  [1] ", "color": "gold"}, {"text": "Stand guard", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 21"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
tellraw @s ["", {"text": "  [2] ", "color": "gold"}, {"text": "Stay at the fire with Tess and Paige", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 22"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
tellraw @s ["", {"text": "  [3] ", "color": "gold"}, {"text": "Be out on the run with Danny", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 23"}, "hoverEvent": {"action": "show_text", "contents": "You come back with the guns, mid-attack, like Cole does."}}]
scoreboard players set @s twd.pending 2
scoreboard players enable @s twd.pick
