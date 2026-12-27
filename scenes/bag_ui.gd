extends Control

const UI := preload("res://core/field_ui.gd")
const CATEGORIES := [
	["ball","精灵球","精灵球"],["heal","药品","伤药"],["key","重要道具","其他"],
	["battle","战斗","力量强化"],
	["berry","树果","橙橙果"],["held","携带物","携带"],["evo","进化道具","火之石"],
	["tera","太晶","太晶"],["tm","学习器","TM"],["other","其他","其他"]
]
signal closed

var on_use: Callable
var items: Array = []
var row_box: VBoxContainer
var scroller: ScrollContainer
var tab_buttons: Array = []
var cur_cat := "heal"
var names: Dictionary = {}
var hero_title: Label
var totals: Label
var empty_state: Label

signal shortcut
var star:Button
var registered:=""
var query:LineEdit
var sorter:Button
var ordering:=0
var offsets:Dictionary={}
var revision:=0
var pockets:Dictionary={}
var remember:=""
const Recovery:=preload("res://core/recovery.gd")
const ORDERS:=["原顺序","按数量","按名称"]
const HINTS:={
	"地区转移器":"前往各地区或异空间","城镇地图":"查看所在位置与路线","自行车":"在户外骑行或下车",
	"学习装置":"分享战斗经验","对战搜寻器":"寻找可以再次挑战的训练家","离洞绳":"回到洞口",
	"神奇糖果":"提升一只伙伴的等级","探险套装":"在神奥进入地下通道","粉末瓶":"查看树果粉末",
	"PP 提升剂":"提高招式 PP 上限","PP极限提升剂":"将 PP 上限提高到最大",
	"力量强化":"战斗中提高攻击","特攻强化":"战斗中提高特攻","防御强化":"战斗中提高防御",
	"命中强化":"战斗中提高命中","速度强化":"战斗中提高速度","要害攻击":"提高命中要害的机会",
	"能力防守":"防止我方能力降低","哞哞鲜奶":"回复 100 点体力","开拓通行证":"查看对战开拓区记录"
}

func setup(p_items:Array)->void:
	items=p_items
	names=Data.load_json("res://content/ui_item_icons.json")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var p:=UI.sheet(self)
	UI.header(p,"背包","",handle_back,2)
	query=UI.search(p,"搜索全部道具、招式或用途",189,4,282,36)
	query.text_changed.connect(_search)
	for i in CATEGORIES.size():
		var group:Array=CATEGORIES[i]
		var b:=UI.button(str(group[1]),_switch.bind(str(group[0])))
		b.set_meta("cat",group[0])
		var art:=UI.glyph(4) if group[0]=="key" else UI.inventory_icon(str(group[2]),names)
		UI.place(b,art,26,2,24,24)
		UI.place(p,b,8+(i%2)*80,54+floori(i/2.0)*52,76,49)
		tab_buttons.append(b)
		pockets[group[0]]=group
	hero_title=UI.label("",16,UI.GREEN)
	UI.place(p,hero_title,174,53,89,36)
	totals=UI.label("",12,UI.MUTED)
	UI.place(p,totals,265,53,103,36)
	star=UI.button("设快捷",func():shortcut.emit())
	UI.place(p,star,270,53,94,36)
	sorter=UI.button("",_sort)
	UI.place(p,sorter,369,53,103,36)
	scroller=UI.scroll(p,Vector2(171,94),Vector2(301,218))
	row_box=UI.list_box(scroller,5)
	var satchel:=UI.art("res://assets/emerald/ui/bag.png")
	satchel.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	UI.place(p,satchel,282,122,78,74)
	satchel.name="EmptyPocket"
	empty_state=UI.wrapped("",14,UI.MUTED)
	empty_state.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(p,empty_state,185,198,266,64)
	empty_state.mouse_filter=Control.MOUSE_FILTER_IGNORE
	_switch(cur_cat)

func _search(q:String)->void:
	if remember=="":offsets[cur_cat]=scroller.scroll_vertical
	remember=q.strip_edges()
	scroller.scroll_vertical=0
	refresh()
	if remember=="":_restore_offset(int(offsets.get(cur_cat,0)),revision)

func _switch(cat:String)->void:
	if remember=="":offsets[cur_cat]=scroller.scroll_vertical
	cur_cat=cat
	query.text=""
	remember=""
	scroller.scroll_vertical=0
	refresh()
	_restore_offset(int(offsets.get(cat,0)),revision)

func _sort()->void:
	ordering=(ordering+1)%ORDERS.size()
	offsets.clear()
	scroller.scroll_vertical=0
	refresh()

func _category(obj:Dictionary)->String:
	var title:=str(obj.get("name",""))
	if title.contains("招式学习器") or title.contains("秘传学习器"):return "tm"
	var cat:=Data.bag_category(str(obj.get("category","other")))
	if cat=="other" or cat=="":
		if Recovery.HEAL_TABLE.has(Recovery.key_for(title)):return "heal"
		if obj.has("berry"):return "berry"
		if obj.has("tera"):return "tera"
		if obj.has("held"):return "held"
	for group in CATEGORIES:
		if cat==group[0]:return cat
	return "other"

static func describe(item:Dictionary,cat:String)->String:
	var nm:=str(item.get("name",""))
	var key:=Recovery.key_for(nm)
	if Recovery.HEAL_TABLE.has(key):return Recovery.describe(Recovery.HEAL_TABLE[key])
	if HINTS.has(key):return HINTS[key]
	if Data.tm_map.has(nm):
		var move:=Data.move_of(int(Data.tm_map[nm]))
		return "%s  ·  %s属性"%[move.get("name",""),Data.type_name(str(move.get("type","normal")))]
	if nm.contains("钓竿"):return "面朝水面使用"
	if nm.ends_with("增强剂"):return "提高伙伴的基础点数"
	if cat=="berry":
		var berry:=Data.berry_def(str(item.get("berry","")))
		return str(berry.get("desc","树果 · 给伙伴吃或携带"))
	if cat=="held":
		var held:Dictionary=Data.held_items.get(str(item.get("held","")),{})
		return str(held.get("desc","给伙伴携带"))
	if str(item.get("desc",""))!="":return str(item.desc)
	return str({"ball":"在野外战斗中投出","battle":"在战斗中使用","evo":"查看能进化的伙伴","tera":"更改伙伴的太晶属性","tm":"让伙伴学习招式","key":"重要道具 · 按剧情使用"}.get(cat,"旅行道具"))

func _matches(nm:String,cat:String,hint:String)->bool:
	if remember=="":return cat==cur_cat
	var term:=remember.replace(" ","")
	var code:=nm.replace("秘传学习器","HM").replace("招式学习器","TM")
	var haystack:=(nm+" "+str(pockets[cat][1])+" "+hint+" "+code).replace(" ","")
	return haystack.containsn(term)

func _restore_offset(value:int,version:int)->void:
	if value<=0:return
	# Wait for the VBox to report its new height. An immediate assignment
	# is clamped to the previous pocket's much shorter scrollbar range.
	await get_tree().process_frame
	if version==revision and is_inside_tree():scroller.scroll_vertical=value

func refresh()->void:
	revision+=1
	var previous:=scroller.scroll_vertical
	UI.clear(row_box)
	for btn in tab_buttons:
		UI.style_button(btn,remember=="" and btn.get_meta("cat")==cur_cat)
		btn.add_theme_font_size_override("font_size",12)
		for mode in ["normal","pressed","hover","disabled"]:btn.get_theme_stylebox(mode).content_margin_top=24
		btn.size.y=49
	hero_title.text=str(pockets[cur_cat][1]) if remember=="" else "全部口袋"
	sorter.text=ORDERS[ordering]+"  ›"
	var pending:Array=[]
	var units:=0
	for obj in items:
		if not obj is Dictionary or int(obj.get("count",0))<=0:continue
		var cat:=_category(obj)
		if remember=="" and cat!=cur_cat:continue
		var nm:=str(obj.get("name",""))
		var hint:=describe(obj,cat)
		if not _matches(nm,cat,hint):continue
		pending.append({"name":nm,"cat":cat,"hint":hint,"count":int(obj.count),"serial":pending.size()})
		units+=int(obj.count)
	if ordering==1:pending.sort_custom(func(a,b):return a.count>b.count if a.count!=b.count else a.serial<b.serial)
	if ordering==2:pending.sort_custom(func(a,b):return a.name.naturalnocasecmp_to(b.name)<0)
	for entry in pending:_add_row(entry)
	star.visible=remember=="" and cur_cat=="key"
	totals.visible=not star.visible
	totals.text="%d 种 · %d 件"%[pending.size(),units] if units<10000 else "%d 种道具"%pending.size()
	empty_state.visible=pending.is_empty()
	empty_state.get_parent().get_node("EmptyPocket").visible=empty_state.visible
	empty_state.text="这个口袋还没有道具。" if remember=="" else "没有找到匹配的道具。"
	_restore_offset(previous,revision)

func _add_row(entry:Dictionary)->void:
	var nm:String=entry.name
	var b:=UI.button("",_use.bind(nm))
	b.custom_minimum_size.y=50
	b.add_theme_stylebox_override("pressed",UI.box(UI.PALE,UI.GREEN))
	b.accessibility_name=nm+"，"+entry.hint+"，剩余%d件"%entry.count
	row_box.add_child(b)
	var key:=nm if names.has(nm) or nm in UI.STOCK or nm in UI.SUPPLY_ICONS else str(pockets[entry.cat][2])
	if nm.contains("秘传学习器"):key="HM"
	elif nm.contains("招式学习器"):key="TM"
	UI.place(b,UI.inventory_icon(key,names),4,5,40,40)
	var title:=UI.label(nm,14 if nm.length()<=11 else 12)
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(b,title,48,2,175,24)
	var action:=UI.label(entry.hint,11,UI.MUTED)
	action.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(b,action,48,25,234,21)
	var qty:=UI.label("×%d   ›"%entry.count,13,UI.GREEN)
	if nm==Data.REGION_TRANSFER_ITEM:qty.text="选地区  ›"
	elif nm==registered:qty.text="快捷  ★"
	qty.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(b,qty,221,2,61,24)

func _use(nm: String) -> void:
	if on_use.is_valid():
		on_use.call(nm)

func handle_back() -> bool:
	closed.emit()
	queue_free()
	return true
