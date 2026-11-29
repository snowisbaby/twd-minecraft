tellraw @s ["", {"text": "Boone is beating Marcus and holding a gun on the group. Cole is about to cuff him to a pipe.", "color": "gray", "italic": true}]
tellraw @s {"text": "What do you do?", "color": "yellow"}
tellraw @s ["", {"text": "  [1] ", "color": "gold"}, {"text": "Help Cole cuff Boone", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 11"}, "hoverEvent": {"action": "show_text", "contents": "Click to choose"}}]
tellraw @s ["", {"text": "  [2] ", "color": "gold"}, {"text": "Talk Boone down", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 12"}, "hoverEvent": {"action": "show_text", "contents": "If Boone isn't left on the roof, nobody goes back for him and the camp isn't left short-handed."}}]
tellraw @s ["", {"text": "  [3] ", "color": "gold"}, {"text": "Go back for him with Marcus", "color": "white", "underlined": true, "clickEvent": {"action": "run_command", "value": "/trigger twd.pick set 13"}, "hoverEvent": {"action": "show_text", "contents": "A second trip into Atlanta leaves the camp even thinner."}}]
scoreboard players set @s twd.pending 1
scoreboard players enable @s twd.pick
