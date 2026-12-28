extends "res://scenes/battle_ui.gd"

var alola_totem: Dictionary={}
var companion := false
var positions := 2
var shift_button: Button
var previous_order:Button
var orders := {}
var selection := 0
var target := 0
var boxes := {"a":[],"b":[]}
var sprites := {"a":[],"b":[]}
var target_buttons := []
var animations := {}

func _opening_line()->String:
	if alola_totem.is_empty():return super._opening_line()
	challenge_label="霸主考验"
	return "%s 出现了！" % trainer_name

func report_members(side:String)->Array:
	var team:Array=player_team if side=="a" else enemy_team
	var active:Array=[]
	for index in battle.lanes[side]:
		if index>=0 and index<team.size():active.append(team[index])
	return active

func _battle_engine(seed_value: int):
	var engine:=preload("res://core/double_battle.gd").new(seed_value)
	engine.positions=positions
	engine.alola_totem=alola_totem
	return engine

const CARD_WIDTH:=184

func _make_hpbox(pos:Vector2,c:Dictionary,_player:bool)->Control:
	# Scaling the single battle texture to three rows clips the XP bar and
	# makes level / status text subpixel. Use independent two-line cards.
	var box:=Panel.new()
	UI.place(self,box,pos.x,pos.y,CARD_WIDTH,40)
	box.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for entry in [["Name",13,7,0,100,21],["Lv",11,107,0,40,21],["Badge",11,145,0,35,21],
		["HP",11,81,19,68,19],["Condition",11,149,19,32,19]]:
		var label:=UI.label("",entry[1],Cards.ALERT if entry[0]=="Condition" else HUD_INK)
		label.name=entry[0]
		label.clip_text=true
		if entry[0]!="Name":label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		UI.place(box,label,entry[2],entry[3],entry[4],entry[5])
	for kind in ["Track","Fill"]:
		var bar:=ColorRect.new()
		bar.name=kind
		bar.color=Color("#587269")
		bar.mouse_filter=Control.MOUSE_FILTER_IGNORE
		UI.place(box,bar,8,26,72,6)
	_update_hpbox(box,c)
	return box

func _build()->void:
	super._build()
	boxes.a=[player_hp]
	boxes.b=[enemy_hp]
	sprites.a=[player_sprite]
	sprites.b=[enemy_sprite]
	for i in range(1,positions):
		boxes.a.append(_make_hpbox(Vector2.ZERO,battle.cur_a(),true))
		boxes.b.append(_make_hpbox(Vector2.ZERO,battle.cur_b(),false))
		sprites.a.append(_make_sprite(battle.cur_a(),Vector2.ZERO,1.55,true))
		sprites.b.append(_make_sprite(battle.cur_b(),Vector2.ZERO,1.35))
	if positions==3:
		shift_button=UI.button("移到中央",func():_select_action("shift"))
		UI.place(self,shift_button,122,271,106,36)
	for i in positions:
		var enemy_pos:=Vector2(5,4+i*42)
		boxes.b[i].position=enemy_pos
		boxes.a[i].position=Vector2(291,180-(positions-1-i)*42)
		var button:=Button.new()
		for style in ["normal","disabled","pressed","hover","focus"]:
			var tint:=Color.TRANSPARENT if style in ["normal","disabled"] else UI.SUN
			var ring:=UI.box(Color.TRANSPARENT,tint,5)
			ring.set_border_width_all(2)
			button.add_theme_stylebox_override(style,ring)
		button.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		button.pressed.connect(_select_target.bind(i))
		target_buttons.append(button)
		UI.place(self,button,enemy_pos.x,enemy_pos.y,CARD_WIDTH,40)
	previous_order=UI.button("重选指令",_reconsider)
	UI.place(self,previous_order,15,271,102,36)
	_refresh_hp()

func _select_target(i:int)->void:
	if state!="menu" or is_instance_valid(sheet) or not battle.viable("b",i):return
	target=i
	battle.focus(selection,target)
	_refresh_targets()

func _highlight(side:String,lane:int)->void:
	var box:Control=boxes[side][lane]
	var active:bool=state=="menu" and lane==(selection if side=="a" else target)
	var tint:Color=UI.GREEN if side=="a" else Cards.ALERT
	var skin:=UI.box((UI.PALE if side=="a" else Color("#ffefd4")) if active else UI.CARD,tint if active else HUD_INK,5)
	skin.set_border_width_all(2 if active else 1)
	box.add_theme_stylebox_override("panel",skin)
	var badge:Label=box.get_node("Badge")
	badge.add_theme_color_override("font_color",tint)
	if side=="a":
		badge.text="指令" if active else ("已选" if orders.has(lane) and state=="menu" else "")
	else:
		badge.text=("目标" if active else "点选") if state=="menu" else ""

func _refresh_targets()->void:
	if is_instance_valid(shift_button):shift_button.visible=state=="menu" and selection!=1 and menu.visible
	if is_instance_valid(previous_order):previous_order.visible=state=="menu" and menu.visible and not orders.is_empty()
	for i in positions:
		var b:Button=target_buttons[i]
		b.visible=state=="menu" and battle.viable("b",i)
		b.disabled=not b.visible
		if b.visible:b.accessibility_name="瞄准 "+_display_name(enemy_team[battle.lanes.b[i]])
		for side in ["a","b"]:_highlight(side,i)

func _open_moves()->void:
	super._open_moves()
	_refresh_targets()

func _begin_resolve()->void:
	super._begin_resolve()
	msg.position=Vector2(16,242)
	msg.size=Vector2(437,64)
	msg.add_theme_font_size_override("font_size",15)
	_refresh_targets()

func _open_commands(focus_key:="fight",prompt:="")->void:
	if orders.is_empty():selection=battle.choose_lane("a",0)
	target=battle.choose_lane("b",maxi(0,target))
	if selection<0 or target<0:return
	battle.focus(selection,target)
	super._open_commands(focus_key,prompt)
	_refresh_targets()
	if previous_order.visible or (shift_button and shift_button.visible):
		msg.position=Vector2(16,231 if field_label.text=="" else 244)
		msg.size=Vector2(211,36 if field_label.text=="" else 24)
		msg.add_theme_font_size_override("font_size",13)
		if prompt=="":msg.text=_display_name(battle.cur_a())+" 的行动"
		if previous_order.visible:
			previous_order.size.x=102 if shift_button and shift_button.visible else 213
	elif prompt=="":
		msg.text=_display_name(battle.cur_a())+" 的行动\n点对方血条选择目标"

func _on_move(i: int) -> void:
	if state=="menu": _select_action("move:%d"%i)

func _in_play(i:int)->bool:
	return i in battle.lanes.a

func _slot_mark(i:int)->String:
	if orders.values().any(func(order):return order.move=="switch:%d"%i):return "待换"
	return super._slot_mark(i)

func _can_switch(i:int)->bool:
	return super._can_switch(i) and _slot_mark(i)!="待换"

func _do_switch(i:int)->void:
	if state!="menu" or not _can_switch(i):return
	_select_action("switch:%d"%i)

func _reservations()->Array:
	var result:=[]
	for order in orders.values():
		if order.has("supply"):result.append(order.supply)
	return result

func _order_supply(act:Dictionary)->void:
	if not stock.valid(act):
		if state=="menu":_open_commands("bag","现在使用没有效果。")
		return
	_select_action("item",{"supply":act})

func _select_action(choice:String,extra:Dictionary={})->void:
	if state!="menu" or orders.has(selection):return
	orders[selection]={"move":choice,"target":target}
	orders[selection].merge(extra)
	for i in positions:
		if orders.has(i) or not battle.viable("a",i):continue
		if companion and battle.groups.a[i]=="second":continue
		selection=i
		_open_commands()
		return
	_begin_resolve()
	pending.clear()
	for lane in orders:
		var order:Dictionary=orders[lane]
		battle.focus(lane,order.target)
		if order.has("supply"):
			stock.apply(order.supply)
		elif order.has("transform"):
			var result:Dictionary=battle.use_tera("a") if order.transform=="tera" else battle.transform("a",order.transform)
			_queue_health(pending.size(),"a",battle.active_a,battle.cur_a())
			pending.append(result.text)
		elif order.move.begins_with("z:") and not alola_rules:
			var result:Dictionary=battle.use_z("a",int(order.move.get_slice(":",1)))
			pending.append(result.text)
	battle.focus(selection,target)
	_queue_turn(choice,"")
	msg.text=""
	wait=_dur(0.1)

func _do_z(idx:int)->void:
	if not _has_z_move() or idx<0 or idx>=battle.cur_a().moves.size():return
	if int(battle.cur_a().pp[idx])>0 and battle.z_move_of(battle.cur_a(),battle.cur_a().moves[idx])>0:
		_select_action("z:%d"%idx)

func _has_z_move()->bool:
	if alola_rules and orders.values().any(func(order):return order.move.begins_with("z:")):return false
	return super._has_z_move()

func _forms()->Array:
	for lane in orders:
		var i:int=battle.lanes.a[lane]
		if i>=0 and (player_team[i].has("kalos_intent") or player_team[i].get("galar_intent",false)):return []
	return super._forms()

func _do_transform(form_key:String)->void:
	if not _forms().any(func(f):return f.key==form_key):return
	if kalos_rules or alola_rules or battle.galar_rules:super._do_transform(form_key)
	else:_select_action("item",{"transform":form_key})

func _do_tera()->void:
	if battle.can_use_tera("a"):_select_action("item",{"transform":"tera"})

func _reconsider()->void:
	if state!="menu" or orders.is_empty():return
	selection=orders.keys().back()
	target=int(orders[selection].target)
	orders.erase(selection)
	_open_commands()

func handle_back()->void:
	if state=="menu" and not orders.is_empty() and not is_instance_valid(sheet) and menu.visible:
		_reconsider()
		return
	super.handle_back()

func _queue_turn(player: String,_opponent: String) -> void:
	if not orders.has(selection): orders[selection]={"move":player,"target":target}
	line_offset=pending.size()
	if frontier_rules!=null and frontier_rules.kind=="palace":
		for lane in orders:
			if str(orders[lane].move).begins_with("move:"):
				battle.focus(lane,battle.choose_lane("b",int(orders[lane].target)))
				orders[lane].move=frontier_rules.choose(battle,"a",true)
	battle.round_actions(orders)
	pending.append_array(battle.log)
	battle.log.clear()
	orders.clear()
	if health_cues.has(pending.size()): pending.append("")

func _queue_health(line: int, side: String, slot: int, mon: Dictionary) -> void:
	if state!="resolve":return
	var lane: int = battle.lanes[side].find(slot)
	if lane<0:return
	var index := line_offset+line
	var samples: Array = health_cues.get_or_add(index,[])
	samples.append({"side":side,"lane":lane,"slot":slot,"mon":mon.duplicate()})

func _play_health(index: int) -> void:
	for sample in health_cues.get(index,[]):
		var box = boxes[sample.side][sample.lane]
		var before := int(box.get_meta("shown_hp",sample.mon.hp))
		var same := int(box.get_meta("slot",-1))==int(sample.slot)
		var key: String = "%s%d"%[sample.side,sample.lane]
		if animations.has(key): animations[key].kill()
		_update_hpbox(box,sample.mon)
		box.set_meta("slot",sample.slot)
		if same and before!=int(sample.mon.hp):
			var draw_hp := func(hp: float): _draw_hp(box,roundi(hp),int(sample.mon.max_hp))
			draw_hp.call(before)
			var tween := create_tween()
			tween.tween_method(draw_hp,float(before),float(sample.mon.hp),_dur(0.42))
			animations[key]=tween

func _refresh_hp() -> void:
	if boxes.a.size()!=positions: return
	for side: String in ["a","b"]:
		var group: Array = battle.team_a if side=="a" else battle.team_b
		for i in positions:
			var idx: int=battle.lanes[side][i]
			var box: Control=boxes[side][i]
			var sprite: TextureRect=sprites[side][i]
			box.visible=idx>=0
			sprite.visible=idx>=0
			if idx<0:continue
			_update_hpbox(box,group[idx])
			box.set_meta("slot",idx)
			_apply_appearance(sprite,group[idx])
			var factor:=1.6 if side=="a" else 1.5
			if positions==3:factor=1.31
			if group[idx].has("galar_base_hp"):factor*=1.17
			var feet:=float(sprite.texture.get_meta("feet",56))
			sprite.scale=Vector2.ONE*factor
			var left:=11.+i*126 if side=="a" else 224.+i*128
			var baseline:=float(217-i*13 if side=="a" else 100+i*18)
			if positions==3:
				left=4.+i*94 if side=="a" else 194.+i*94
				baseline=float(217-i*10 if side=="a" else 77+i*9)
			var ground_y:=baseline-feet*factor
			sprite.position=Vector2(left,ground_y)
			sprite.set_meta("ground_y",ground_y)
	_refresh_targets()
	_refresh_field_label()
