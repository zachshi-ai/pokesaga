extends Control
## Each row pairs one item with a compatible form. A single mirror works
## for three different species, so show all three, with one stock count.
signal closed
signal give(item_name:String,item_key:String)
const FusionScript:=preload("res://core/fusion.gd")
const UI:=preload("res://core/field_ui.gd")
var rows:VBoxContainer
var scroller:ScrollContainer
var tip:Label
var search:LineEdit
var group:Button
var only_party:=false
var roster:Dictionary={}
var quantity:=Callable()
var counts:Dictionary={}
var entries:Array=[]

func setup(party:Array=[],stock:=Callable())->void:
	quantity=stock
	for mon in party:
		if mon is Dictionary:roster[int(mon.get("species_id",0))]=true
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var page:=UI.sheet(self)
	UI.header(page,"形态道具台","在队伍里选择携带物品",handle_back,12)
	group=UI.button("只看同行",toggle)
	UI.place(page,group,9,54,112,37)
	search=LineEdit.new()
	search.placeholder_text="搜索道具、形态或宝可梦"
	search.clear_button_enabled=true
	search.add_theme_font_size_override("font_size",14)
	search.add_theme_color_override("font_color",UI.INK)
	search.add_theme_color_override("font_placeholder_color",UI.MUTED)
	search.add_theme_color_override("caret_color",UI.GREEN)
	search.add_theme_stylebox_override("normal",UI.box(UI.CARD))
	search.add_theme_stylebox_override("focus",UI.box(Color.TRANSPARENT,UI.GREEN))
	UI.place(page,search,128,54,343,37)
	search.text_changed.connect(func(_text):_refresh())
	scroller=UI.scroll(page,Vector2(9,98),Vector2(462,182))
	rows=UI.list_box(scroller,5)
	tip=UI.label("",13,UI.MUTED)
	UI.place(page,tip,13,283,455,32)
	for pair in FusionScript.ITEM_FORMS:
		var key:String=pair[0]
		var sid:int=pair[1]
		var form:=FusionScript.form_for_item(sid,key)
		var label:=str(Data.form_of(sid,form).get("label",""))
		var species:=str(Data.species_of(sid).get("name",""))
		entries.append({"key":key,"sid":sid,"form":form,"label":label,"species":species,"title":Data.item_name(key)})
	_refresh()

func toggle()->void:
	only_party=not only_party
	UI.style_button(group,only_party)
	group.text="显示全部" if only_party else "只看同行"
	_refresh()

func _refresh()->void:
	UI.clear(rows)
	counts.clear()
	scroller.scroll_vertical=0
	var q:=search.text.strip_edges()
	for entry in entries:
		if only_party and not roster.has(entry.sid):continue
		if q!="" and not (entry.title+" "+entry.species+" "+entry.label+" "+str(entry.sid)).containsn(q):continue
		var card:=Panel.new()
		card.custom_minimum_size.y=56.
		card.add_theme_stylebox_override("panel",UI.box(UI.CARD))
		rows.add_child(card)
		UI.place(card,UI.portrait(entry.sid,entry.form),4,3,50,50)
		UI.place(card,UI.label(entry.title,15),62,3,180,25)
		var target:=UI.label(entry.species+"  ·  "+entry.label,12,UI.MUTED)
		target.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(card,target,62,26,266,24)
		var owned:=UI.label("",11,UI.GREEN)
		owned.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		UI.place(card,owned,240,4,92,24)
		counts.get_or_add(entry.title,[]).append(owned)
		var take:=UI.button("领取",receive.bind(entry),true)
		take.accessibility_name="领取"+entry.title+"，"+entry.species
		UI.place(card,take,348,7,94,42)
	tip.text="匹配到 %d 种形态"%rows.get_child_count()
	if not rows.get_child_count():
		var note:=UI.wrapped("没有匹配的条目。可以切回全部或换个关键词。",14,UI.MUTED)
		note.custom_minimum_size.y=134
		note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		rows.add_child(note)
	_stock()

func _stock()->void:
	if quantity.is_valid():
		for item_name in counts:
			for label in counts[item_name]:label.text="已有 %d"%int(quantity.call(item_name))

func receive(entry:Dictionary)->void:
	if is_queued_for_deletion():return
	give.emit(entry.title,entry.key)
	tip.text="获得了%s。给%s携带就能改变形态。"%[entry.title,entry.species]
	tip.add_theme_color_override("font_color",UI.GREEN)
	_stock()

func handle_back()->void:
	if is_queued_for_deletion():return
	hide()
	closed.emit()
	queue_free()
