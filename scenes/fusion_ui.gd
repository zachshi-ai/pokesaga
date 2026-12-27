extends Control
## Use the same inventory counter as the researcher at this centre.
const UI:=preload("res://core/field_ui.gd")
const FusionScript:=preload("res://core/fusion.gd")
signal closed
signal changed(msg:String)
var party:Array=[]
var rows:VBoxContainer
var scroller:ScrollContainer
var tip:Label
var desk:=Callable()
var card:Control

func setup(p_party:Array,counter:=Callable())->void:
	party=p_party
	desk=counter
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	card=UI.sheet(self)
	UI.header(card,"融合工坊","宝可梦中心",handle_back,12)
	scroller=UI.scroll(card,Vector2(10,53),Vector2(460,203))
	rows=UI.list_box(scroller,6)
	tip=UI.wrapped("合体后可在这里分离。分离时请留一个队伍空位。",12,UI.MUTED)
	UI.place(card,tip,13,263,312 if desk.is_valid() else 452,48)
	if desk.is_valid():
		UI.place(card,UI.button("形态道具台  ›",desk,true),335,265,135,44)
	_refresh()

func _refresh()->void:
	UI.clear(rows)
	var opts:=FusionScript.options(party)
	var separate:=FusionScript.unfusable(party)
	if separate:
		rows.add_child(UI.label("可以分离",14,UI.GREEN))
		for member in separate:
			var m:Dictionary=party[member.base]
			var line:="分离    %s  ＋  %s"%[Data.species_of(m.species_id).name,m.fused_part.name]
			var b:=UI.button(line,_separate.bind(member.base))
			b.custom_minimum_size.y=46
			rows.add_child(b)
	if opts:
		rows.add_child(UI.label("选择合体的伙伴",14,UI.GREEN))
		for option in opts:
			var b:=UI.button(option.text,_fuse.bind(option))
			b.custom_minimum_size.y=46
			rows.add_child(b)
	if not opts and not separate:
		rows.add_child(UI.label("还没有可合体的组合。将下列伙伴同时带在队伍中。",13,UI.MUTED))
		for set_ids in [[646,643,644],[800,791,792]]:
			var group:=Panel.new()
			group.custom_minimum_size.y=75.
			group.add_theme_stylebox_override("panel",UI.box(UI.CARD))
			rows.add_child(group)
			for j in 3:
				var sid:int=set_ids[j]
				var label:String=Data.species_of(sid).name
				var available:=party.any(func(m):return m is Dictionary and int(m.get("species_id",0))==sid)
				var centre:int=68+j*155
				UI.place(group,UI.portrait(sid),centre-24,1,48,48)
				UI.center(group,label+(" · 同行" if available else ""),12,UI.GREEN if available else UI.INK,centre-68,48,136,23)
			UI.center(group,"＋",18,UI.MUTED,131,12,28,28)
			UI.center(group,"或",14,UI.MUTED,285,12,28,28)

func _fuse(o:Dictionary)->void:
	var name_after:=FusionScript.fuse(party,o.base,o.part,o.form)
	tip.text="合体失败。" if name_after.is_empty() else name_after+" 合体完成！"
	if not name_after.is_empty():changed.emit(tip.text)
	_refresh()

func _separate(slot:int)->void:
	var msg:=FusionScript.unfuse(party,slot)
	tip.text=msg if msg!="" else "分离失败。"
	if msg!="" and not msg.contains("满了"):changed.emit(msg)
	_refresh()

func handle_back()->void:
	if is_queued_for_deletion():return
	hide()
	closed.emit()
	queue_free()
