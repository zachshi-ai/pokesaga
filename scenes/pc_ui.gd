extends Control
## Only the party and the one or two boxes participating in a move enter
## the undo record. Never replace the whole save or bypass Journey.storage_lock.
const Party:=preload("res://core/party.gd")
const UI:=preload("res://core/field_ui.gd")
const Cards:=preload("res://core/member_cards.gd")
const BOXES:=Party.BOX_COUNT
const PER_BOX:=Party.BOX_SIZE
const FILTERS:=["全部","非空","有空位"]

signal closed
var boxes:Array=[]
var party:Array=[]
var box_index:=0
var on_change:=Callable()
var showing_party:=false
var notice:=""
var contents:Control
var scroller:ScrollContainer
var modal:Control
var results:GridContainer
var query:LineEdit
var filter_button:Button
var count_label:Label
var box_filter:=0
var restore_scroll:=0
var previous:Dictionary={}
var highlighted:Array=[]
var exchange_index:=-1
var move_index:=-1
var arranging:=false
var directory_entries:Array=[]
var proposed_name:LineEdit

func setup(p_boxes:Array,p_party:Array)->void:
	boxes=p_boxes
	party=p_party
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_refresh()

func _at(index:int)->Dictionary:
	while boxes.size()<=index:
		boxes.append({"name":"箱子 %d"%(boxes.size()+1),"mons":[]})
	if not boxes[index] is Dictionary:boxes[index]={}
	if not boxes[index].get("mons") is Array:boxes[index].mons=[]
	if str(boxes[index].get("name","")).strip_edges()=="":boxes[index].name="箱子 %d"%(index+1)
	return boxes[index]

func _current()->Dictionary:
	return _at(box_index)

func _box_title(index:int)->String:
	var fallback:="箱子 %d"%(index+1)
	if index>=boxes.size() or not boxes[index] is Dictionary:return fallback
	var box_name:=str(boxes[index].get("name",fallback)).strip_edges()
	return fallback if box_name==fallback or box_name=="" else "%d  %s"%[index+1,box_name]

func _refresh()->void:
	UI.clear(self)
	modal=null
	var p:=UI.sheet(self)
	var box:=_current()
	var size_now:=Party.occupied(party)
	var stored:=Party.occupied(box.mons)
	var title:="电脑　队伍 %d/%d"%[size_now,Party.MAX_SIZE]
	UI.header(p,title,"",handle_back,3)
	var full:=exchange_index>=0
	var putting:=showing_party!=full
	var manage:=UI.button("结束整理" if arranging else "整理",_organize,arranging)
	manage.disabled=full
	UI.place(p,manage,281,4,76,36)
	var find:=UI.button("查找 · 200 箱",_directory)
	find.disabled=full
	UI.place(p,find,362,4,109,36)
	if full:
		var m:Dictionary=party[exchange_index] if showing_party else box.mons[exchange_index]
		var desc:=UI.label("与"+Cards.title(m)+"交换",14,UI.GREEN)
		desc.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(p,desc,12,54,304,36)
		UI.place(p,UI.button("取消交换",_cancel_pending),326,54,145,36)
	else:
		UI.place(p,UI.button("从队伍存入",_mode.bind(true),showing_party),8,53,103,38)
		UI.place(p,UI.button("从箱子取出",_mode.bind(false),not showing_party and not arranging),115,53,103,38)
		var left:=UI.button("‹",_turn.bind(-1))
		left.accessibility_name="上一箱"
		UI.place(p,left,224,53,38,38)
		var tag:=UI.button(_box_title(box_index),_directory)
		tag.accessibility_name="选择箱子 "+tag.text
		tag.clip_text=true
		UI.place(p,tag,266,53,162,38)
		var right:=UI.button("›",_turn.bind(1))
		right.accessibility_name="下一箱"
		UI.place(p,right,432,53,39,38)
	var values:Array=party if putting else box.mons
	scroller=UI.scroll(p,Vector2(8,96),Vector2(464,184))
	var grid:=Cards.grid(scroller,Vector2.ZERO,Vector2.ZERO)
	grid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	contents=grid
	var first_match:Button
	for i in values.size():
		if not values[i] is Dictionary or values[i].is_empty():continue
		var hit:=not putting and highlighted.has(i)
		var b:=Cards.slot(grid,values[i],i,_select.bind(i),"找到" if hit else "",43,hit)
		if hit and not is_instance_valid(first_match):first_match=b
	if grid.get_child_count()==0:
		UI.center(p,"队伍里还没有伙伴" if putting else "这个箱子还是空的",16,UI.INK,20,139,440,38)
		UI.center(p,"点「从箱子取出」查看寄存的伙伴。" if putting else "点「从队伍存入」寄存队员，或查找其他箱子。",13,UI.MUTED,12,181,456,28)
	if is_instance_valid(first_match):scroller.ensure_control_visible.call_deferred(first_match)
	else:scroller.set_deferred("scroll_vertical",restore_scroll)
	var tip:="点选队员存入" if putting else "点选伙伴取回队伍"
	if arranging:tip="选一只移到其他箱子"
	var footer:=UI.label("%d / 30   ·   %s"%[stored,notice if notice!="" else tip],12,UI.GREEN if notice!="" else UI.MUTED)
	footer.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(p,footer,11,281,367,36)
	var undo:=UI.button("撤销",_undo)
	undo.disabled=previous.is_empty() or full
	UI.place(p,undo,385,281,86,36)

func _mode(value:bool)->void:
	showing_party=value
	arranging=false
	exchange_index=-1
	highlighted=[]
	restore_scroll=0
	notice=""
	_refresh()

func _turn(dir:int)->void:
	box_index=posmod(box_index+dir,BOXES)
	notice=""
	highlighted=[]
	restore_scroll=0
	_refresh()

func _remember(other:=-1)->void:
	previous={"index":box_index,"box":_current().duplicate(true),"party":party.duplicate(true),
		"showing":showing_party,"scroll":scroller.scroll_vertical}
	if other>=0:
		previous.other=other
		previous.target=_at(other).duplicate(true)

func _commit(message:String)->void:
	notice=message
	exchange_index=-1
	move_index=-1
	highlighted=[]
	if on_change.is_valid():on_change.call(boxes,party)
	_refresh()

func _undo()->void:
	if previous.is_empty():return
	box_index=previous.index
	boxes[box_index]=previous.box
	if previous.has("other"):boxes[previous.other]=previous.target
	party.assign(previous.party)
	showing_party=previous.showing
	restore_scroll=previous.scroll
	arranging=false
	previous={}
	_commit("已撤销上一步")

func _select(i:int)->void:
	var box:=_current()
	var swapping:=exchange_index>=0
	var src:Array=party if showing_party else box.mons
	var dst:Array=box.mons if showing_party else party
	var side:Array=dst if swapping else src
	if i<0 or i>=side.size() or not side[i] is Dictionary or side[i].is_empty():return
	if arranging:
		_directory(i)
		return
	if swapping:
		_swap(i)
		return
	var cap:=PER_BOX if showing_party else Party.MAX_SIZE
	if Party.occupied(dst)>=cap:
		notice="箱子已满，请选一只交换" if showing_party else "队伍已满，请选一只交换"
		exchange_index=i
		restore_scroll=0
		highlighted=[]
		_refresh()
		return
	if showing_party and not _another_ready(i):
		modal=UI.sheet(self)
		UI.header(modal,"确认寄存",_box_title(box_index),handle_back,3)
		var desc:="寄存%s后，队伍中将没有能出战的伙伴。"%Cards.title(src[i])
		UI.place(modal,UI.member_portrait(src[i]),16,68,120,120)
		UI.place(modal,UI.wrapped(desc,16),151,65,304,132)
		UI.place(modal,UI.button("保留在队伍",handle_back),24,218,210,42)
		UI.place(modal,UI.button("仍要存入",_transfer.bind(i),true),242,218,210,42)
		return
	_transfer(i)

func _another_ready(exclude:int)->bool:
	for k in party.size():
		if k!=exclude and party[k] is Dictionary and int(party[k].get("hp",0))>0:return true
	return false

func _transfer(i:int)->void:
	var box:=_current()
	var src:Array=party if showing_party else box.mons
	var dst:Array=box.mons if showing_party else party
	var m:Dictionary=src[i]
	_remember()
	if not Party.insert_into(dst,m,PER_BOX if showing_party else Party.MAX_SIZE):
		previous={}
		notice="无法存入这个位置。"
		_refresh()
		return
	src[i]={}
	if showing_party:
		Party.restore_trim(m,true)
		party.assign(Party.compact(party))
	restore_scroll=scroller.scroll_vertical
	_commit(Cards.title(m)+("已存入"+str(box.name) if showing_party else "已回到队伍"))

func _swap(i:int)->void:
	var box:=_current()
	var team_slot:=exchange_index if showing_party else i
	var stored_slot:=i if showing_party else exchange_index
	var out:Dictionary=party[team_slot]
	var returning:Dictionary=box.mons[stored_slot]
	if out.is_empty() or returning.is_empty():return
	_remember()
	party[team_slot]=returning
	box.mons[stored_slot]=out
	Party.restore_trim(out,true)
	restore_scroll=0
	_commit("%s与%s已交换"%[Cards.title(out),Cards.title(returning)])

func _click_box(i:int)->void:
	_mode(false)
	_select(i)

func _cancel_pending()->void:
	exchange_index=-1
	notice=""
	_refresh()

func _organize()->void:
	if arranging:
		_mode(false)
		return
	modal=UI.sheet(self)
	UI.header(modal,"整理箱子",_box_title(box_index),handle_back,3)
	UI.place(modal,UI.label("箱子名称",14,UI.MUTED),16,62,191,26)
	proposed_name=UI.search(modal,"输入箱子名称",16,93,312,42)
	proposed_name.max_length=9
	proposed_name.text=str(_current().name)
	UI.place(modal,UI.button("保存名称",_rename,true),334,93,130,42)
	UI.place(modal,UI.label("跨箱移动",14,UI.MUTED),16,168,220,28)
	var start:=UI.button("选择要移走的伙伴",_start_move)
	start.disabled=Party.occupied(_current().mons)==0
	if start.disabled:start.text="箱子里还没有伙伴"
	UI.place(modal,start,16,201,448,43)

func _rename()->void:
	var title:=proposed_name.text.strip_edges()
	if title=="":title="箱子 %d"%(box_index+1)
	if title==str(_current().name):
		handle_back()
		return
	_remember()
	_current().name=title
	_commit("已改名为"+title)

func _start_move()->void:
	showing_party=false
	arranging=true
	notice=""
	_refresh()

func _directory(i:=-1)->void:
	move_index=i
	modal=UI.sheet(self)
	var heading:="选择箱子" if i<0 else "移动"+Cards.title(_current().mons[i])
	UI.header(modal,heading,"",handle_back,3)
	count_label=UI.label("",12,UI.MUTED)
	count_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(modal,count_label,313,4,154,36)
	query=UI.search(modal,"箱号、箱名、伙伴名字或 #图鉴号",8,54,352)
	query.text_changed.connect(func(_s):_results())
	filter_button=UI.button("",_filter,true)
	UI.place(modal,filter_button,365,54,106,38)
	filter_button.visible=i<0
	if i>=0:UI.center(modal,"只列有空位",13,UI.MUTED,365,54,106,38)
	var sc:=UI.scroll(modal,Vector2(8,98),Vector2(464,216))
	results=GridContainer.new()
	results.columns=2
	results.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	results.add_theme_constant_override("h_separation",5)
	results.add_theme_constant_override("v_separation",5)
	sc.add_child(results)
	directory_entries=[]
	for index in BOXES:
		var members:Array=[]
		var mons:Array=[]
		if index<boxes.size() and boxes[index] is Dictionary and boxes[index].get("mons") is Array:mons=boxes[index].mons
		for k in mons.size():
			var m=mons[k]
			if not m is Dictionary or m.is_empty():continue
			members.append({"slot":k,"id":int(m.get("species_id",0)),"name":Cards.title(m)})
		directory_entries.append({"id":index,"label":_box_title(index),"members":members})
	_results()

func _filter()->void:
	box_filter=(box_filter+1)%FILTERS.size()
	_results()

func _results()->void:
	UI.clear(results)
	(results.get_parent() as ScrollContainer).scroll_vertical=0
	filter_button.text=FILTERS[box_filter]+"  ›"
	var q:=query.text.strip_edges()
	var id_only:=q.begins_with("#") or q.begins_with("＃")
	var wanted:=q.substr(1).to_int() if id_only else 0
	var found:=0
	for entry in directory_entries:
		var i:int=entry.id
		var members:Array=entry.members
		var total:=members.size()
		if move_index>=0:
			if i==box_index or total>=PER_BOX:continue
		elif (box_filter==1 and not total) or (box_filter==2 and total>=PER_BOX):continue
		var matches:Array=[]
		var first:=""
		var is_box:=q=="" or (i+1==q.to_int() if q.is_valid_int() else not id_only and str(entry.label).containsn(q))
		if q!="" and not q.is_valid_int():
			for row in members:
				if (row.id==wanted and wanted>0) if id_only else str(row.name).containsn(q):
					if not matches:first=row.name
					matches.append(row.slot)
		if not is_box and not matches:continue
		var b:=UI.button("",_go.bind(i,matches))
		b.accessibility_name="前往第%d箱 %s %s"%[i+1,entry.label,first]
		b.add_theme_stylebox_override("pressed",UI.box(UI.PALE,UI.GREEN))
		b.custom_minimum_size=Vector2(0,47)
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		results.add_child(b)
		found+=1
		var title:=UI.label(str(entry.label),13,UI.GREEN if i==box_index else UI.INK)
		title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(b,title,8,2,146,22)
		UI.center(b,"%d / 30"%total,12,Cards.ALERT if total>=PER_BOX else UI.MUTED,154,2,65,22)
		var line:="空箱子"
		if matches:line=first+(" 等 %d 只"%matches.size() if matches.size()>1 else "")
		elif total>0:
			var sample:PackedStringArray=[]
			for n in mini(3,total):sample.append(members[n].name)
			line=" · ".join(sample)
		var preview:=UI.label(line,11,UI.MUTED)
		preview.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(b,preview,8,23,206,21)
	count_label.text="%d / %d 箱"%[found,BOXES]
	if not found:results.add_child(UI.label("没有符合条件的箱子",14,UI.MUTED))

func _go(i:int,matches:Array)->void:
	if move_index>=0:
		var box:=_current()
		var target:=_at(i)
		var m:Dictionary=box.mons[move_index]
		_remember(i)
		if not Party.insert_into(target.mons,m,PER_BOX):
			previous={}
			return
		box.mons[move_index]={}
		arranging=false
		box_index=i
		restore_scroll=0
		_commit(Cards.title(m)+"已移到"+_box_title(i))
		return
	highlighted=matches
	if matches:
		showing_party=false
		arranging=false
	restore_scroll=0
	box_index=i
	notice="浅绿色标出 %d 只匹配的伙伴"%matches.size() if matches else ""
	_refresh()

func handle_back()->bool:
	if is_instance_valid(modal):
		remove_child(modal)
		modal.queue_free()
		modal=null
		move_index=-1
	elif exchange_index>=0:_cancel_pending()
	elif arranging:_mode(false)
	else:
		closed.emit()
		queue_free()
	return true
