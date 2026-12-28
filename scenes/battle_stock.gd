extends RefCounted
## The battle bag shares effects with field medicine. Validate again after
## choosing a teammate and then, for single PP items, a move. Opening a
## page never mutates the battle, spent items or the turn counter.
const UI:=preload("res://core/field_ui.gd")
const Cards:=preload("res://core/member_cards.gd")
const Recovery:=preload("res://core/recovery.gd")
const Bag:=preload("res://scenes/bag_ui.gd")
const Flutes:=preload("res://core/hoenn_items.gd")
const FLUTES:=["蓝色玻璃哨","黄色玻璃哨","红色玻璃哨"]
const NAMES:={"all":"全部","ball":"球","heal":"药品","berry":"树果","battle":"战斗"}
const DEFAULTS:={"ball":"精灵球","berry":"橙橙果","battle":"力量强化","heal":"伤药"}
var owner_view
var tab:="all"
var scroll:ScrollContainer
var offset:=0
var item:Dictionary={}
var icons:Dictionary={}
var last:=""

func _init(view)->void:
	owner_view=view

func available(nm:String)->int:
	var stock:=0
	for it in owner_view.bag:
		if it is Dictionary and it.get("name","")==nm:stock+=maxi(0,int(it.get("count",0)))
	if nm not in FLUTES:
		for act in owner_view._reservations():
			if act.name==nm:stock-=1
	return maxi(stock,0)

func _describe(it:Dictionary)->Dictionary:
	var nm:=str(it.get("name",""))
	var cat:=""
	var eff:Dictionary={}
	if owner_view.trainer_name=="" and owner_view.BALL_BONUS.has(nm):cat="ball"
	elif nm in Data.FIELD_BATTLE_ITEMS.values() or nm in FLUTES or (owner_view.trainer_name=="" and nm=="向尾喵的尾巴"):cat="battle"
	elif it.has("berry") or Data.berry_keys_by_name.has(nm):
		eff=Recovery.for_berry(Data.berry_def(str(it.get("berry",Data.berry_keys_by_name.get(nm,"")))))
		if not eff.is_empty():cat="berry"
	else:
		eff=Recovery.HEAL_TABLE.get(Recovery.key_for(nm),{})
		if not eff.is_empty() and not eff.get("all",false):cat="heal"
	if cat=="":return {}
	var desc:=Recovery.describe(eff) if not eff.is_empty() else Bag.describe(it,cat)
	if nm=="向尾喵的尾巴":desc="立即离开野生战斗"
	if nm in FLUTES:desc=["解除睡眠","解除混乱","解除着迷"][FLUTES.find(nm)]+" · 可重复使用"
	return {"name":nm,"cat":cat,"eff":eff,"desc":desc,"count":available(nm)}

func open(reset:=true)->void:
	if owner_view.state!="menu":return
	if reset:
		offset=0
		last=""
		tab="all"
	var rows:=[]
	var cats:={"all":0}
	var done:={}
	for it in owner_view.bag:
		if not it is Dictionary or int(it.get("count",0))<1 or done.has(str(it.get("name",""))):continue
		var row:=_describe(it)
		if row.is_empty() or row.count<=0:continue
		done[row.name]=true
		rows.append(row)
		cats.all+=1
		cats[row.cat]=int(cats.get(row.cat,0))+1
	if rows.is_empty() and owner_view.trainer_name!="":
		owner_view._open_commands("bag",owner_view.encounter_label()+"不能投球。\n没有可用道具。")
		return
	var sheet:Control=owner_view._book("BallPanel","战斗背包",owner_view.encounter_label()+("  ·  不能投球" if owner_view.trainer_name!="" else ""),2)
	if rows.is_empty():
		UI.center(sheet,"没有可用的战斗道具。",15,UI.MUTED,8,123,464,60)
		return
	if not cats.has(tab):tab="all"
	var width:=469./cats.size()
	var i:=0
	for group in NAMES:
		if group not in cats:continue
		var btn:=UI.button("%s %d"%[NAMES[group],cats[group]],_select_tab.bind(group),tab==group)
		UI.place(sheet,btn,8+roundi(width*i),52,floori(width-5),37)
		i+=1
	scroll=UI.scroll(sheet,Vector2(8,94),Vector2(464,220))
	var grid:=GridContainer.new()
	grid.columns=2
	grid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation",4)
	grid.add_theme_constant_override("v_separation",4)
	scroll.add_child(grid)
	var first:Button
	if icons.is_empty():icons=Data.load_json("res://content/ui_item_icons.json")
	for row in rows:
		if tab!="all" and tab!=row.cat:continue
		var tile:=_tile(row)
		grid.add_child(tile)
		if first==null or row.name==last:first=tile
	if first:first.grab_focus()
	if offset>0:scroll.set_deferred("scroll_vertical",offset)

func _tile(row:Dictionary)->Button:
	var caption:="%s    ×%d"%[row.name,row.count]
	var tile:=UI.button(caption,_pick.bind(row))
	tile.accessibility_name=caption+"  "+str(row.desc)
	tile.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	tile.custom_minimum_size=Vector2(0,52)
	tile.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	tile.alignment=HORIZONTAL_ALIGNMENT_LEFT
	for style in ["normal","pressed","hover","focus"]:
		var box:=tile.get_theme_stylebox(style).duplicate()
		box.content_margin_left=42
		box.content_margin_bottom=21
		tile.add_theme_stylebox_override(style,box)
	var icon:=UI.inventory_icon(row.name,icons)
	if not icon.texture:
		icon.free()
		icon=UI.inventory_icon(DEFAULTS[row.cat],icons)
	UI.place(tile,icon,5,10,32,32)
	var detail:=UI.label(row.desc,11,UI.MUTED)
	detail.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(tile,detail,42,26,175,20)
	return tile

func _select_tab(group:String)->void:
	tab=group
	last=""
	offset=0
	open(false)

func _pick(row:Dictionary)->void:
	if owner_view.state!="menu" or available(row.name)<=0:return
	item=row
	offset=scroll.scroll_vertical
	last=row.name
	match row.cat:
		"ball":owner_view._throw(row.name)
		"battle":owner_view._use_booster(row.name)
		_:targets()

func projected(i:int)->Dictionary:
	var m:Dictionary=owner_view.player_team[i]
	var preview:=m.duplicate(true)
	for reserved in owner_view._reservations():
		if reserved.get("target",-1)==i:
			Recovery.treat(preview,reserved.eff,reserved.get("slot",-1),true)
	return preview

func targets()->void:
	if item.is_empty():return
	var team:Array=owner_view.player_team
	var options:=[]
	var possible:=0
	for i in team.size():
		var m:=projected(i)
		var reason:=Recovery.reason(m,item.eff)
		if owner_view._is_guest(i):reason="同行训练家的伙伴"
		if reason=="":possible+=1
		options.append({"mon":m,"reason":reason})
	var hint:="没有适用的成员" if possible==0 else str(item.desc)
	var sheet:Control=owner_view._book("RemedyPanel",str(item.name),hint,2)
	var grid:=Cards.grid(sheet,Vector2(8,54),Vector2(464,65*ceili(team.size()/3.)-4))
	var first:Button
	for i in team.size():
		var opt:Dictionary=options[i]
		var mark:="同行" if owner_view._is_guest(i) else ""
		if mark=="" and Cards.condition(opt.mon)=="" and owner_view._in_play(i):mark="出场"
		var b:=Cards.slot(grid,opt.mon,i,_target.bind(i),mark)
		b.disabled=opt.reason!=""
		if b.disabled:
			b.modulate=Color(1,1,1,.65)
			b.accessibility_name+="  "+str(opt.reason)
		elif not first or i==owner_view.battle.active_a:first=b
	if first:first.grab_focus()

func _target(i:int)->void:
	if owner_view.state!="menu" or owner_view._is_guest(i):return
	var m:=projected(i)
	if Recovery.reason(m,item.eff)!="":return
	if not item.eff.has("pp") or item.eff.get("multi",false):
		_confirm(i,-1)
		return
	var list:GridContainer=owner_view._list_sheet("MovePP","选择要回复的招式",m.moves.size())
	var can:=Recovery.depleted(m)
	for k in m.moves.size():
		owner_view._row(list,Recovery.pp_caption(m,k),_confirm.bind(i,k),not can.has(k))

func _confirm(i:int,move:int)->void:
	var act:=item.duplicate()
	act.target=i
	act.slot=move
	owner_view._order_supply(act)

func booster(nm:String)->void:
	if owner_view.state!="menu" or available(nm)<=0:return
	if nm=="向尾喵的尾巴" and owner_view.trainer_name=="":
		var battle=owner_view.battle
		battle.over=true
		battle.fled=true
		battle.winner="fled"
		owner_view.item_used.emit(nm)
		owner_view._begin_resolve()
		owner_view.pending=["利用向尾喵的尾巴分散了野生宝可梦的注意，成功逃走了！"]
		return
	owner_view._order_supply({"name":nm,"cat":"battle","eff":{}})

func valid(act:Dictionary)->bool:
	var battle=owner_view.battle
	if battle.over or owner_view.state!="menu" or available(act.name)<=0:return false
	if act.cat=="battle":
		if act.name in FLUTES:return Flutes.flute_effect(projected(battle.active_a),act.name)
		var key:=str(Data.FIELD_BATTLE_ITEMS.find_key(act.name))
		if key=="GUARD_SPEC" and owner_view._reservations().any(func(op):return op.name==act.name):return false
		return battle.can_use_battle_item("a",key)
	var i:=int(act.target)
	if i<0 or i>=owner_view.player_team.size() or owner_view._is_guest(i):return false
	return Recovery.treat(projected(i),act.eff,int(act.slot),true)!=""

func apply(act:Dictionary)->bool:
	var battle=owner_view.battle
	var nm:=str(act.name)
	if battle.over or not owner_view.bag.any(func(it):return it is Dictionary and it.get("name","")==nm and int(it.get("count",0))>0):return false
	var message:="使用了%s！"%nm
	var target:int=battle.active_a
	if act.cat=="battle":
		if nm in FLUTES:
			if not Flutes.flute_effect(battle.cur_a(),nm):return false
		elif not battle.use_battle_item("a",str(Data.FIELD_BATTLE_ITEMS.find_key(nm))):return false
	else:
		target=int(act.target)
		var result:=Recovery.treat(owner_view.player_team[target],act.eff,int(act.slot),true)
		if result=="":return false
		message="%s  ·  %s"%[nm,result]
	if owner_view._in_play(target):
		owner_view._queue_health(owner_view.pending.size(),"a",target,owner_view.player_team[target])
	owner_view.pending.append(message)
	owner_view.pending.append_array(battle.log)
	battle.log.clear()
	if nm not in FLUTES:owner_view.item_used.emit(nm)
	return true
