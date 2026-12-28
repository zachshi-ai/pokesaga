extends Control
## One draft and one commit for the whole editor. Numeric fields and
## confirmations are local sheets. Back always unwinds one visible layer.
const UI:=preload("res://core/field_ui.gd")
const Cards:=preload("res://core/member_cards.gd")
const Catalog:=preload("res://core/dex_catalog.gd")
const Party:=preload("res://core/party.gd")
const Recovery:=preload("res://core/recovery.gd")
const Work:=preload("res://core/workbench.gd")
const Growth:=preload("res://core/growth.gd")
const Pad:=preload("res://scenes/number_pad.gd")
const Bag:=preload("res://scenes/bag_ui.gd")
const PAGES:={"party":"队伍","bag":"背包","base":"种族值"}
const TITLES:={"base":"选择物种","member":"选择物种","move":"选择招式","item":"添加道具","form":"选择形态","ability":"选择特性","tera":"太晶属性"}
const PAGE_SIZE:=8
signal closed
signal changed
var submit:Callable
var original_party:Array
var original_bag:Array
var original_overrides:Dictionary
var party:Array
var bag:Array
var overrides:Dictionary
var edited_species:Dictionary={}
var dirty:=false
var history:Array=[]
var tab:="party"
var slot:=-1
var source_slot:=-1
var section:="属性"
var base_id:=1
var picker:=""
var move_slot:=0
var page:=0
var query:=""
var bag_filter:=""
var bag_offset:=0
var goods:Dictionary
var species_ids:Array
var move_ids:Array
var body:VBoxContainer
var top:Control
var scroller:ScrollContainer
var modal:Control
var toolbar:Control
var save_button:Button
var status:Label
var undo_button:Button
var head_text:Label
var filter:LineEdit
var current_cat:=""
var version:=0

func setup(p_party:Array,p_bag:Array,p_overrides:Dictionary)->void:
	original_party=p_party
	original_bag=p_bag
	original_overrides=p_overrides
	party=Party.compact(p_party.duplicate(true))
	bag=p_bag.duplicate(true)
	overrides=p_overrides.duplicate(true)
	goods=Work.catalogue(bag)
	species_ids=Data.species.keys()
	move_ids=Data.moves.keys()
	species_ids.sort()
	move_ids.sort()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	var bg:=ColorRect.new()
	bg.color=UI.PAPER
	UI.place(self,bg,0,0,480,320)
	UI.header(self,"","",handle_back,11)
	head_text=UI.label("修改器",18)
	UI.place(self,head_text,108,2,124,40)
	status=UI.center(self,"",12,UI.MUTED,224,4,82,36)
	undo_button=_at(self,"撤销",_undo,308,4,72)
	save_button=_at(self,"保存",save_changes,386,4,86,36,true)
	top=Control.new()
	UI.place(self,top,8,52,464,36)
	toolbar=Control.new()
	UI.place(self,toolbar,8,93,464,36)
	scroller=UI.scroll(self,Vector2(8,93),Vector2(464,221))
	body=UI.list_box(scroller,5)
	_render()

func _at(parent:Control,caption:String,action:Callable,x:float,y:float,w:float,h:=36,on:=false)->Button:
	var button:=UI.button(caption,action,on)
	button.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(parent,button,x,y,w,h)
	return button

func _strip(parent:Control,captions:Array,current:String,callback:Callable)->void:
	var width:=469.0/captions.size()
	for i in captions.size():
		var caption:=str(captions[i])
		_at(parent,caption,callback.bind(caption),roundi(i*width),0,floori(width-5),36,caption==current)

func _remember()->void:
	var offset:=scroller.scroll_vertical if tab=="bag" and picker=="" else bag_offset
	history.append({"party":party.duplicate(true),"bag":bag.duplicate(true),"overrides":overrides.duplicate(true),
		"edited":edited_species.duplicate(),"tab":tab,"slot":slot,"section":section,"base":base_id,
		"source":source_slot,"offset":offset,"filter":bag_filter})
	if history.size()>20:history.pop_front()

func _undo()->void:
	if history.is_empty():return
	var frame:Dictionary=history.pop_back()
	party=frame.party
	bag=frame.bag
	overrides=frame.overrides
	edited_species=frame.edited
	tab=frame.tab
	slot=frame.slot if frame.slot>=0 and not party[frame.slot].is_empty() else -1
	picker=""
	base_id=frame.base
	section=frame.section
	source_slot=frame.source
	bag_offset=frame.offset
	bag_filter=frame.filter
	_render()

func _check()->void:
	dirty=overrides!=original_overrides or party!=Party.compact(original_party) or bag!=original_bag
	save_button.disabled=not dirty
	undo_button.disabled=history.is_empty()
	status.text="待保存" if dirty else ""
	status.add_theme_color_override("font_color",Cards.ALERT if dirty else UI.MUTED)

func save_changes(close_panel:=true)->void:
	_dismiss()
	if dirty:
		var units:=Party.compact(party.duplicate(true))
		if not edited_species.is_empty():
			Data.apply_species_overrides(overrides)
			Work.refresh_storage(units,edited_species)
		var stock:=bag.duplicate(true)
		var patch:=overrides.duplicate(true)
		if submit.is_valid():
			if not submit.call(units,stock,patch,edited_species):
				if not edited_species.is_empty():Data.apply_species_overrides(original_overrides)
				_notice("没能保存","修改仍在草稿里。检查存储空间后可以再次保存。")
				return
			original_party=units
			original_bag=stock
			original_overrides=patch
		else:
			original_party.assign(units)
			original_bag.assign(stock)
			original_overrides.clear()
			original_overrides.merge(patch)
		party=units.duplicate(true)
		history.clear()
		edited_species.clear()
		_check()
		changed.emit()
	if close_panel:discard_changes()
	else:_render()

func discard_changes()->void:
	if is_queued_for_deletion():return
	queue_free()
	closed.emit()

func _dismiss()->void:
	if is_instance_valid(modal):
		remove_child(modal)
		modal.queue_free()
		modal=null

func _ask(title:String,desc:String,actions:Array)->void:
	_dismiss()
	modal=UI.sheet(self,Color("#0c313395"))
	var card:=Panel.new()
	card.add_theme_stylebox_override("panel",UI.box(UI.PAPER,UI.LINE,10))
	UI.place(modal,card,35,74,410,172)
	UI.place(card,UI.label(title,18),16,8,377,32)
	var detail:=UI.wrapped(desc,14,UI.MUTED)
	UI.place(card,detail,16,42,376,65)
	var width:=386./actions.size()
	for i in actions.size():
		var item:Array=actions[i]
		var btn:=_at(card,item[0],item[1],14+i*width,114,width-5,44,i==0)
		if i==0:btn.grab_focus()

func _notice(title:String,desc:String)->void:
	_ask(title,desc,[["知道了",_dismiss]])

func handle_back()->void:
	if is_instance_valid(modal):_dismiss()
	elif picker!="":_finish_picker()
	elif tab=="base" and source_slot>=0:
		tab="party"
		slot=source_slot
		source_slot=-1
		_render()
	elif slot>=0:_switch("party")
	elif dirty:
		_ask("还有改动没保存","保存将更新队伍、背包和种族值。\n放弃修改会清除当前草稿。",
			[["继续编辑",_dismiss],["放弃修改",discard_changes],["保存并离开",save_changes]])
	else:discard_changes()

func _switch(dest:String)->void:
	_remember_scroll()
	tab=dest
	slot=-1
	source_slot=-1
	picker=""
	_render()

func _set_section(which:String)->void:
	section=which
	_render()

func _remember_scroll()->void:
	if tab=="bag" and picker=="":bag_offset=scroller.scroll_vertical

func _restore_scroll(offset:int,token:int)->void:
	await get_tree().process_frame
	if token==version:scroller.scroll_vertical=offset

func _render()->void:
	version+=1
	UI.clear(top)
	UI.clear(toolbar)
	UI.clear(body)
	scroller.scroll_vertical=0
	body.add_theme_constant_override("separation",5)
	_check()
	head_text.text=str(TITLES.get(picker,"修改器"))
	var secondary:=picker!="" or tab=="bag"
	toolbar.visible=secondary
	scroller.position.y=134 if secondary else 93
	scroller.size.y=180 if secondary else 222
	if picker!="":
		_build_picker()
		return
	if tab=="party" and slot>=0:
		_strip(top,["属性","训练","招式","物种"],section,_set_section)
		_member()
		return
	_strip(top,PAGES.values(),PAGES[tab],func(title):_switch(PAGES.find_key(title)))
	match tab:
		"party":_list_party()
		"bag":_bag_page()
		"base":_base_page()

func _grid(columns:=2)->GridContainer:
	var grid:=GridContainer.new()
	grid.columns=columns
	grid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation",5)
	grid.add_theme_constant_override("v_separation",4)
	body.add_child(grid)
	return grid

func _line(height:=40,parent:Control=null)->Control:
	var line:=Control.new()
	line.custom_minimum_size=Vector2(0,height)
	line.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	(parent if parent else body).add_child(line)
	return line

func _list_party()->void:
	var grid:=_grid(3)
	for i in party.size():
		var m:Dictionary=party[i]
		var tile:=Cards.slot(grid,m,i,_select_member.bind(i),"",52)
		if m.is_empty() and (i==0 or not party[i-1].is_empty()):
			tile.disabled=false
			tile.text="＋  添加成员"

func _select_member(i:int)->void:
	slot=i
	section="属性"
	if party[i].is_empty():_open_picker("member")
	else:_render()

func _cycle(by:int)->void:
	slot=posmod(slot+by,Party.occupied(party))
	_render()

func _member()->void:
	var m:Dictionary=party[slot]
	var header:=_line(42)
	var many:=Party.occupied(party)>1
	_at(header,"‹",_cycle.bind(-1),0,1,40,40).disabled=not many
	UI.place(header,UI.member_portrait(m),44,0,42,42)
	var info:=UI.label("%02d   %s   Lv.%d"%[slot+1,Cards.title(m),int(m.level)],14)
	info.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(header,info,91,0,203,42)
	var hp:=UI.label("HP "+Cards.life(m),13,UI.GREEN)
	hp.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(header,hp,295,0,121,42)
	_at(header,"›",_cycle.bind(1),424,1,40,40).disabled=not many
	match section:
		"属性":_attributes(m)
		"训练":_training(m)
		"招式":_moves(m)
		"物种":_species(m)

func _pad(caption:String,value:int,lower:int,upper:int,callback:Callable)->void:
	_dismiss()
	modal=Pad.new()
	add_child(modal)
	modal.setup(caption,value,lower,upper,func(v:int):
		_dismiss()
		callback.call(v),_dismiss)

func _adjust(caption:String,value:int,lower:int,upper:int,callback:Callable)->void:
	_pad(caption,value,lower,upper,func(v):
		if v!=value:callback.call(v))

func _number(row:Control,caption:String,value:int,lo:int,hi:int,callback:Callable,x:=0,width:=226,h:=39)->void:
	var text:=UI.label(caption,14)
	text.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(row,text,x,0,width-153,h)
	var left:=x+width-149
	_at(row,"−",callback.bind(value-1),left,0,40,h).disabled=value<=lo
	var btn:=_at(row,str(value),_adjust.bind(caption,value,lo,hi,callback),left+44,0,61,h)
	btn.accessibility_name=caption+" "+str(value)
	_at(row,"＋",callback.bind(value+1),left+109,0,40,h).disabled=value>=hi

func _set_number(m:Dictionary,field:String,value:int)->void:
	_remember()
	m[field]=value
	if field=="level":
		m.exp=Growth.exp_for_level(value,str(Data.species_of(int(m.species_id)).get("growth","medium_fast")))
		Party.recalc(m,true)
	elif field=="hp":
		m.hp_text="%d/%d"%[value,int(m.max_hp)]
		if value==0:Recovery.clear_status(m,false)
	_render()

func _restore(m:Dictionary,full:bool)->void:
	_remember()
	if full:
		m.hp=m.max_hp
		m.hp_text=Cards.life(m).replace(" ","")
		Recovery.clear_status(m,false)
	var pp:=[]
	for mid in m.moves:pp.append(Recovery.pp_limit(m,int(mid)))
	m.pp=pp
	_render()

func _attributes(m:Dictionary)->void:
	var row:=_line()
	_number(row,"等级",int(m.level),1,100,func(v):_set_number(m,"level",v))
	_number(row,"当前体力",int(m.hp),0,int(m.max_hp),func(v):_set_number(m,"hp",v),237)
	row=_line()
	_number(row,"亲密度",int(m.get("friendship",70)),0,255,func(v):_set_number(m,"friendship",v))
	_at(row,"完全恢复",_restore.bind(m,true),237,0,110,40)
	_at(row,"恢复全部 PP",_restore.bind(m,false),352,0,111,40)
	row=_line()
	_at(row,"特性   "+str(m.get("ability_name","无"))+"  ›",_open_picker.bind("ability"),0,0,226,40)
	_at(row,"太晶属性   "+Data.type_name(str(m.get("tera_type","")))+"  ›",_open_picker.bind("tera"),237,0,226,40)
	var line:=_line(30)
	var text:=Cards.condition(m)
	for stat in ["atk","def","spa","spd","spe"]:
		text+="    "+str(Party.STAT_LABELS[stat])+" "+str(int(m.stats.get(stat,1)))
	UI.center(line,text.strip_edges(),13,UI.MUTED,0,0,464,30)

func _training(m:Dictionary)->void:
	var total:=0
	for n in m.get("effort",{}).values():total+=int(n)
	var heading:=_line(27)
	UI.place(heading,UI.label("个体值    0 至 31",13,UI.MUTED),0,0,146,27)
	UI.place(heading,UI.label("努力值    %d / 510"%total,13,UI.MUTED),151,0,158,27)
	UI.meter(heading,315,12,148,total/510.)
	for i in 3:
		var r:=_line(42)
		for j in 2:
			var key:String=Party.STAT_LABELS.keys()[i*2+j]
			var caption:String=Party.STAT_LABELS[key]
			var x:=237*j
			var iv:=int(m.get("ivs",{}).get(key,31))
			var trained:bool=m.get("hyper_trained",{}).get(key,false)
			var ev:=int(m.get("effort",{}).get(key,0))
			var cap:=maxi(0,mini(252,510-total+ev))
			UI.place(r,UI.label(caption,14),x,0,50,42)
			var iv_label:="个体 "+("特训" if trained else str(iv))
			var iv_btn:=_at(r,iv_label,_adjust.bind(caption+"个体值"+("（特训后按 31 算）" if trained else ""),iv,0,31,_effort.bind(m,key,true)),x+47,0,82,42)
			iv_btn.accessibility_name=caption+"个体值"
			var ev_btn:=_at(r,"努力 "+str(ev),_adjust.bind(caption+"努力值",ev,0,cap,_effort.bind(m,key,false)),x+134,0,92,42)
			ev_btn.accessibility_name=caption+"努力值"

func _effort(v:int,m:Dictionary,key:String,is_iv:bool)->void:
	_remember()
	if is_iv:m.alola_ivs=true
	m.get_or_add("ivs" if is_iv else "effort",{})[key]=v
	Party.recalc(m,true)
	_render()

func _moves(m:Dictionary)->void:
	var moves:Array=m.get("moves",[])
	for i in mini(moves.size()+1,4):
		var row:=_line(39)
		if i==moves.size():
			_at(row,"＋  学习招式",_move_picker.bind(i),0,0,464,39)
			break
		var mid:=int(moves[i])
		var move:=Data.move_of(mid)
		var cap:=Recovery.pp_limit(m,mid)
		var pp:=int(m.pp[i]) if m.get("pp",[]).size()>i else cap
		var b:=_at(row,"",_move_picker.bind(i),0,0,306,39)
		var label:=str(move.get("name","招式"))
		b.accessibility_name="更换招式 "+label
		UI.center(b,str(i+1),13,UI.MUTED,4,0,23,39)
		var nm:=UI.label(label,14)
		nm.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(b,nm,33,0,137,39)
		UI.center(b,Data.type_name(str(move.get("type",""))),13,UI.GREEN,175,0,45,39)
		var power:=int(move.get("power",0))
		UI.center(b,("威力 %d"%power if power>0 else "变化")+"  ›",12,UI.MUTED,217,0,85,39)
		_at(row,"PP   %d / %d"%[pp,cap],_adjust.bind(label+" 的 PP",pp,0,cap,_pp.bind(m,i)),311,0,153,39)

func _pp(v:int,m:Dictionary,i:int)->void:
	_remember()
	var pp:Array=m.get_or_add("pp",[])
	while pp.size()<m.moves.size():pp.append(Recovery.pp_limit(m,m.moves[pp.size()]))
	pp[i]=v
	_render()

func _species(m:Dictionary)->void:
	var id:=int(m.species_id)
	var row:=_line(39)
	_at(row,"更换物种   No.%04d  %s  ›"%[id,Data.species_of(id).name],_open_picker.bind("member"),0,0,302,39)
	_at(row,"编辑种族值",_edit_member_base,307,0,157,39)
	var info:=Catalog.form_label(id,str(m.get("form","")),"默认形态")
	row=_line(39)
	_at(row,"形态    "+info+"  ›",_open_picker.bind("form"),0,0,464,39)
	row=_line(39)
	var labels:=["普通","★  星星闪","◇  方块闪"]
	for i in labels.size():
		var state:String=Party.SHINY_KINDS[i]
		var btn:=_at(row,labels[i],_set_shiny.bind(m,state),i*156,0,152,39,Party.shiny_kind(m)==state)
		btn.accessibility_name=labels[i].right(3) if i else "普通"
	row=_line(39)
	var note:="移除会把携带物放回背包"
	if m.has("fused_part"):note="请先在融合工坊分离"
	elif not _can_remove():note="请保留一名可出战的成员"
	UI.place(row,UI.label(note,13,UI.MUTED),3,0,285,39)
	var discard:=_at(row,"移除此成员",_request_removal,307,0,157,39)
	discard.disabled=not _can_remove()
	if not discard.disabled:discard.add_theme_color_override("font_color",Cards.ALERT)

func _can_remove()->bool:
	if slot<0 or party[slot].has("fused_part"):return false
	for i in party.size():
		if i!=slot and int(party[i].get("hp",0))>0 and not party[i].get("is_egg",false):return true
	return false

func _request_removal()->void:
	if not _can_remove():return
	_ask("移除这名成员？","%02d   %s 将被删除。\n成员不会进入盒子，保存前可以撤销。"%[slot+1,Cards.title(party[slot])],
		[["保留成员",_dismiss],["确认移除",_remove_member]])

func _remove_member()->void:
	_dismiss()
	if not _can_remove():return
	_remember()
	Work.return_items(party[slot],bag)
	party[slot]={}
	party=Party.compact(party)
	_switch("party")

func _set_shiny(m:Dictionary,kind:String)->void:
	if Party.shiny_kind(m)==kind:return
	_remember()
	Party.set_shiny_kind(m,kind)
	_render()

func _edit_member_base()->void:
	base_id=int(party[slot].species_id)
	source_slot=slot
	tab="base"
	slot=-1
	_render()

func _base_page()->void:
	var row:=_line(39)
	var clean:Dictionary=Data.base_species.get(base_id,Data.species_of(base_id))
	var patch:Dictionary=overrides.get(str(base_id),{})
	var select:=_at(row,"No.%04d   %s   ·   选择物种"%[base_id,clean.name],_open_picker.bind("base"),0,0,284,39)
	select.alignment=HORIZONTAL_ALIGNMENT_LEFT
	_at(row,"恢复此物种默认值",_reset_base,289,0,175,39).disabled=patch.is_empty()
	for i in 4:
		row=_line(39)
		for j in 2:
			var index:=i*2+j
			if index==7:
				UI.center(row,"保存会更新队伍和盒子里的同种成员",12,UI.MUTED,232,0,232,39)
				continue
			var stat:String=Party.STAT_LABELS.keys()[index] if index<6 else "catch_rate"
			var caption:String=Party.STAT_LABELS.get(stat,"捕获率")
			var original:=int(clean.get("catch_rate",45)) if index==6 else int(clean.base[stat])
			if stat in patch:caption+=" *"
			_number(row,caption,int(patch.get(stat,original)),1,255,_base_change.bind(stat),237*j)

func _base_change(value:int,key:String)->void:
	_set_override(base_id,key,value)
	_render()

func _set_override(sid:int,key:String,value:int)->void:
	_remember()
	var patch:Dictionary=overrides.get_or_add(str(sid),{})
	var source:Dictionary=Data.base_species.get(sid,Data.species_of(sid))
	var default_value:=int(source.get("catch_rate",45)) if key=="catch_rate" else int(source.base[key])
	if value==default_value:
		patch.erase(key)
		if patch.is_empty():overrides.erase(str(sid))
	else:patch[key]=clampi(value,1,255)
	edited_species[sid]=true
	_check()

func _reset_base()->void:
	_remember()
	overrides.erase(str(base_id))
	edited_species[base_id]=true
	_render()

func _bag_page()->void:
	filter=UI.search(toolbar,"在背包中查找",0,0,295,36)
	filter.text=bag_filter
	filter.text_changed.connect(func(q):
		bag_filter=q
		bag_offset=0
		_list_bag())
	_at(toolbar,"＋  添加道具",_open_picker.bind("item"),300,0,164,36,true)
	_list_bag()

func _list_bag()->void:
	version+=1
	UI.clear(body)
	for i in bag.size():
		var it:Dictionary=bag[i]
		var caption:=str(it.name)
		if bag_filter.strip_edges()!="" and not (caption+" "+Bag.describe(it,str(it.get("category","")))).to_lower().contains(bag_filter.strip_edges().to_lower()):continue
		var row:=_line(40)
		var amount:=int(it.get("count",0))
		if Work.locked(it):
			UI.place(row,UI.label("%s    × %d"%[caption,amount],14),3,0,308,40)
			UI.center(row,"剧情道具  ·  只读",13,UI.MUTED,320,0,130,40)
		else:
			_number(row,caption,amount,1,maxi(9999,amount),_amount.bind(i),0,372,40)
			_at(row,"移除",_remove_item.bind(i),378,0,76,40)
	if body.get_child_count()==0:body.add_child(UI.label("背包里没有匹配的道具",14,UI.MUTED))
	_restore_scroll(bag_offset,version)

func _amount(value:int,i:int)->void:
	_remember()
	_remember_scroll()
	bag[i].count=value
	_render()

func _remove_item(i:int)->void:
	if Work.locked(bag[i]):return
	_remember()
	_remember_scroll()
	bag.remove_at(i)
	_render()

func _move_picker(i:int)->void:
	move_slot=i
	_open_picker("move")

func _open_picker(kind:String)->void:
	if kind in ["form","member"] and slot>=0 and party[slot].has("fused_part"):
		_notice("正在合体","到宝可梦中心的融合工坊分离后，就能分别编辑物种和形态。")
		return
	_remember_scroll()
	picker=kind
	query=""
	current_cat=""
	page=0
	_render()

func _finish_picker()->void:
	if slot>=0 and party[slot].is_empty():slot=-1
	picker=""
	_render()

func _build_picker()->void:
	var hint:="按名称、编号或英文关键词搜索"
	if picker=="item":hint="按道具名、效果或招式搜索"
	elif picker in ["form","ability","tera"]:hint="按名称搜索"
	filter=UI.search(top,hint,0,0,464,36)
	filter.text=query
	filter.text_changed.connect(func(q):
		query=q
		page=0
		_picker_rows())
	_picker_rows()

func _categories()->void:
	_dismiss()
	modal=UI.sheet(self)
	UI.header(modal,"道具分类","",_dismiss,2)
	var names:={"":"全部道具"}
	for cat in Bag.CATEGORIES:
		if goods.values().any(func(g):return g.get("category","")==cat[0]):names[cat[0]]=cat[1]
	var i:=0
	for key in names:
		_at(modal,names[key],_category.bind(key),8+(i%3)*156,55+(i/3)*65,151,59,current_cat==key)
		i+=1

func _category(key:String)->void:
	_dismiss()
	current_cat=key
	page=0
	_picker_rows()

func _page(n:int)->void:
	page=n
	_picker_rows()

func _jump(n:int)->void:
	_page(n-1)

func _choices()->Array:
	var q:=query.strip_edges().to_lower().trim_prefix("#").trim_prefix("no.").replace("-","_")
	var choices:=[]
	var m:Dictionary=party[slot] if slot>=0 else {}
	match picker:
		"item":
			for nm in goods:
				var it:Dictionary=goods[nm]
				var cat:=str(it.get("category","other"))
				if current_cat!="" and current_cat!=cat:continue
				if q!="" and not (nm+" "+Bag.describe(it,cat)+" "+str(it.get("held",it.get("berry","")))).to_lower().contains(q):continue
				choices.append([nm,nm])
		"form":
			if q=="" or "默认形态".contains(q):choices.append(["","默认形态"])
			for f in Data.forms_of(int(m.species_id)):
				if f.get("kind","") in ["mega","gmax"] or f.get("battle",false):continue
				var key:=str(f.get("key",""))
				var original:=str(f.get("label",""))
				var label:=Catalog.form_label(int(m.species_id),key,original)
				if q=="" or (label+" "+original+" "+key).to_lower().contains(q):choices.append([key,label])
		"ability":
			for id in Data.stats_of(int(m.species_id),str(m.get("form",""))).get("abilities",[]):
				var trait_row:Dictionary=Data.abilities.get(int(id),{})
				var name_text:=str(trait_row.get("name",""))
				if name_text!="" and (q=="" or (name_text+" "+str(trait_row.get("key",""))).to_lower().contains(q)):
					choices.append([int(id),name_text])
		"tera":
			for key in Data.tera_shards:
				var caption:=Data.type_name(key)
				if q=="" or (caption+" "+key).to_lower().contains(q):choices.append([key,caption])
		_:
			var is_move:=picker=="move"
			if is_move and q=="" and move_slot<m.moves.size() and m.moves.size()>1:choices.append([0,"移除此招式"])
			var ids:=move_ids if is_move else species_ids
			for id in ids:
				var entry:=Data.move_of(id) if is_move else Data.species_of(id)
				var name_text:=str(entry.get("name",""))
				var num:="%04d"%int(id)
				if q!="" and not (num.contains(q) or name_text.to_lower().contains(q) or str(entry.get("key","")).to_lower().contains(q)):continue
				var desc:="   "+Data.type_name(str(entry.get("type",""))) if is_move else ""
				var row:=[id,"%s   %s%s"%[num,name_text,desc]]
				if q==name_text.to_lower() or (q.is_valid_int() and int(q)==int(id)):choices.push_front(row)
				else:choices.append(row)
	return choices

func _picker_rows()->void:
	UI.clear(body)
	UI.clear(toolbar)
	var choices:=_choices()
	var pages:=maxi(1,ceili(float(choices.size())/PAGE_SIZE))
	page=clampi(page,0,pages-1)
	if picker=="item":
		var category:="全部"
		for c in Bag.CATEGORIES:
			if current_cat==c[0]:category=c[1]
		_at(toolbar,category+"  ▾",_categories,0,0,131)
	else:
		UI.center(toolbar,"共 %d 项"%choices.size(),13,UI.MUTED,0,0,130,36)
	_at(toolbar,"‹ 上一页",_page.bind(page-1),136,0,90).disabled=page==0
	_at(toolbar,"%d / %d 页  ▾"%[page+1,pages],_adjust.bind("跳转到页",page+1,1,pages,_jump),231,0,139).disabled=pages<2
	_at(toolbar,"下一页 ›",_page.bind(page+1),375,0,89).disabled=page+1==pages
	if choices.is_empty():
		var note:="没有匹配项" if picker!="item" else "没有匹配的可添加道具。剧情道具需要在旅途中获得。"
		body.add_child(UI.label(note,14,UI.MUTED))
		return
	var grid:=_grid()
	var m:Dictionary=party[slot] if slot>=0 else {}
	var current={"ability":m.get("ability"),"tera":m.get("tera_type"),"form":m.get("form"),"member":m.get("species_id"),"base":base_id}.get(picker)
	for pair in choices.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE):
		var label:=str(pair[1])
		var b:=UI.button(label,_choose.bind(pair[0]),pair[0]==current)
		b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.y=42
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		grid.add_child(b)
		if picker in ["member","base","form"]:
			var id:=int(m.species_id) if picker=="form" else int(pair[0])
			var form:=str(pair[0]) if picker=="form" else ""
			b.text=""
			b.accessibility_name=label
			UI.place(b,UI.portrait(id,form),4,2,38,38)
			var name_line:=UI.label(label,13,UI.CARD if pair[0]==current else UI.INK)
			name_line.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			UI.place(b,name_line,50,0,174,42)
		elif picker=="item":
			var amount:=_stock(label)
			if amount>0:b.text+="   ×%d"%amount
		elif picker=="move" and int(pair[0]) in m.moves:
			b.text+="   已学"

func _stock(nm:String)->int:
	for it in bag:
		if it.name==nm:return int(it.count)
	return 0

func _add(amount:int,nm:String)->void:
	_remember()
	Work.give(bag,goods[nm],amount)
	bag_offset=0
	bag_filter=nm
	_finish_picker()

func _choose(key:Variant)->void:
	if picker=="item":
		var old:=_stock(key)
		if old>=9999:
			_notice("数量已满","背包里已有 %d 个%s。"%[old,key])
			return
		_pad("添加%s    现有 %d 个"%[key,old],1,1,9999-old,_add.bind(key))
		return
	if picker=="base":
		base_id=int(key)
		_finish_picker()
		return
	_remember()
	var m:Dictionary=party[slot]
	match picker:
		"form":
			m.erase("kalos_trim_until")
			Party.set_form(m,str(key))
		"move":Work.assign(m,move_slot,int(key))
		"ability":
			m.ability=int(key)
			m.ability_name=str(Data.abilities[m.ability].name)
		"tera":
			m.tera_type=str(key)
			m.tera_changed=true
		"member":
			var sid:=int(key)
			if m.is_empty():
				var moves:=Growth.moves_learned({"species_id":sid},-1,5)
				if moves.is_empty():moves=[33]
				party[slot]=Party.make(sid,5,moves.slice(maxi(0,moves.size()-4)))
				party[slot].berry=""
			else:Work.change_species(m,sid)
	_finish_picker()
