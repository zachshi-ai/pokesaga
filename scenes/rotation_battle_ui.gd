extends "res://scenes/battle_ui.gd"

var rotate_buttons: Array[Button] = []

func _battle_engine(seed_value: int):
	return preload("res://core/rotation_battle.gd").new(seed_value)

func _build() -> void:
	super._build()
	for i in 3:
		var button:=UI.button("",_rotate.bind(i))
		button.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(self,button,9+i*89,62,85,39)
		button.hide()
		rotate_buttons.append(button)

func _rotate(seat: int) -> void:
	if state!="menu" or seat>=battle.platform.a.size():return
	if battle.rotate("a",battle.platform.a[seat]):
		_refresh_hp()
		_open_commands()

func _open_commands(focus_key: String="fight",prompt: String="") -> void:
	super._open_commands(focus_key,prompt)
	if prompt=="" and battle.platform.a.size()>1:msg.text=_display_name(battle.cur_a())+" 的行动\n点姓名轮转到前排"
	for i in rotate_buttons.size():
		var button:=rotate_buttons[i]
		button.visible=i<battle.platform.a.size()
		if button.visible:
			var slot: int=battle.platform.a[i]
			button.disabled=slot==battle.active_a
			button.text=Cards.title(player_team[slot])
			button.add_theme_stylebox_override("disabled",UI.box(UI.GREEN,UI.GREEN))
			button.add_theme_color_override("font_disabled_color",UI.CARD)
			button.accessibility_name="轮转至"+str(player_team[slot].name)

func _on_command_kind(kind: String) -> void:
	if kind!="report":
		for button in rotate_buttons:button.hide()
	super._on_command_kind(kind)

func _slot_mark(i:int)->String:
	if battle.active_a!=i and i in battle.platform.a:return "轮转"
	return super._slot_mark(i)

func _can_switch(i:int)->bool:
	if i in battle.platform.a:return i!=battle.active_a and player_team[i].hp>0
	return super._can_switch(i)

func _do_switch(index: int) -> void:
	if index in battle.platform.a:
		_rotate(battle.platform.a.find(index))
	else:super._do_switch(index)
