extends Control
## The three shop layouts share one order sheet and one checked checkout.
## Stock, price modifiers and story counters are provided by Boot.
signal closed

const FieldUI:=preload("res://core/field_ui.gd")
const Satchel:=preload("res://scenes/bag_ui.gd")
const WARN:=Color("#a13c26")
const GROUPS:=["全部","补给","树果","携带","进化"]
var goods:Array=[]
var evolution_catalog:Array=[]
var show_catalog:=false
var money:=0
var rows:Control
var scroller:ScrollContainer
var money_label:Label
var tip:Label
var quantity:Callable
var sale:Callable
var icons:Dictionary
var overlay:Control
var selected:=-1
var amount:=0
var limit:=0
var counter:Label
var remaining:Label
var purchase:Button
var changes:Array=[]
var working:=false
var search:LineEdit
var catalog_tab:Button
var filters:Array=[]
var group_filter:="全部"
var saved_filter:=""
var saved_offset:=0
var local_by_name:Dictionary={}
var locations:Dictionary={}
var evolution_notes:Dictionary={}

func preview_evolutions(party:Array,region:String)->void:
	var growth:=preload("res://core/growth.gd")
	for m in party:
		if not m is Dictionary or m.is_empty():continue
		for rule in growth.item_evolutions(m.duplicate(),region):
			var nm:=Data.evo_item_name(str(rule.item))
			var next:=Data.stats_of(int(rule.to),str(rule.get("form","")))
			var note:="%s → %s"%[m.get("name",""),next.get("name","")]
			if not evolution_notes.has(nm):evolution_notes[nm]=[]
			if note not in evolution_notes[nm]:evolution_notes[nm].append(note)

func _describe(offer:Dictionary)->String:
	if not Data.bag_evo_key(offer).is_empty():
		var targets:Array=evolution_notes.get(str(offer.name),[])
		if targets.is_empty():return "进化道具 · 目前没有适合的队员"
		var text:="、".join(targets.slice(0,2))
		if targets.size()>2:text+=" 等 %d 种"%targets.size()
		return text
	return Satchel.describe(offer,str(offer.get("category","other")))

func setup(p_goods:Array,p_money:int)->void:
	goods=p_goods
	evolution_catalog=Data.load_shop().filter(func(g):return g.get("category")=="evo")
	money=p_money
	icons=Data.load_json("res://content/ui_item_icons.json")
	_build()

static func _group(item:Dictionary)->String:
	if not Data.bag_evo_key(item).is_empty():return "进化"
	match item.get("category",""):
		"berry":return "树果"
		"held","tera":return "携带"
		"evo":return "进化"
	return "补给"

func _build()->void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var paper:=FieldUI.sheet(self)
	FieldUI.header(paper,"商店","",handle_back)
	paper.get_node("Heading/Return").text="返回"
	search=FieldUI.search(paper,"搜索商品或用途",145,4,184,36)
	search.text_changed.connect(func(_s):
		scroller.scroll_vertical=0
		_refresh())
	money_label=FieldUI.label("",14,FieldUI.GREEN)
	money_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	FieldUI.place(paper,money_label,331,4,138,36)
	var regions:=Data.travel_regions()
	for entry in evolution_catalog:
		locations[entry.name]=str(regions.get(str(entry.get("region","")),{}).get("name","异地"))
	var present:Dictionary={}
	for i in goods.size():
		var item:Dictionary=goods[i]
		local_by_name[str(item.name)]=i
		present[_group(item)]=true
	var count:=present.size()+1 if present.size()>1 else 1
	var width:=floori(330./count)
	for title in GROUPS:
		if title!="全部" and (not present.has(title) or count==1):continue
		var tab:=FieldUI.button(title,_turn_filter.bind(title))
		if count==1:tab.text="本店货架 · %d 种"%goods.size()
		FieldUI.place(paper,tab,8+filters.size()*width,53,width-4,36)
		filters.append(tab)
	catalog_tab=FieldUI.button("进化材料产地",Callable())
	catalog_tab.toggle_mode=true
	catalog_tab.toggled.connect(_toggle_catalog)
	FieldUI.place(paper,catalog_tab,339,53,133,36)
	scroller=FieldUI.scroll(paper,Vector2(8,95),Vector2(464,184))
	rows=FieldUI.list_box(scroller,5)
	tip=FieldUI.label("点选商品可查看效果和购买数量",12,FieldUI.MUTED)
	tip.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	FieldUI.place(paper,tip,11,281,457,35)
	_refresh()

func _toggle_catalog(enabled:bool)->void:
	if show_catalog==enabled:return
	show_catalog=enabled
	if enabled:
		saved_filter=search.text
		saved_offset=scroller.scroll_vertical
	search.text="" if enabled else saved_filter
	scroller.scroll_vertical=0
	catalog_tab.text="返回本店货架" if enabled else "进化材料产地"
	tip.add_theme_color_override("font_color",FieldUI.MUTED)
	tip.text="标出地区的道具需前往当地购买" if enabled else "点选商品可查看效果和购买数量"
	_refresh()
	if not enabled and saved_offset>0:
		await get_tree().process_frame
		if is_inside_tree() and not show_catalog and saved_offset>0:scroller.scroll_vertical=saved_offset

func _turn_filter(label:String)->void:
	if show_catalog:catalog_tab.button_pressed=false
	group_filter=label
	tip.text="点选商品可查看效果和购买数量"
	tip.add_theme_color_override("font_color",FieldUI.MUTED)
	search.text=""
	scroller.scroll_vertical=0
	saved_offset=0
	_refresh()

func _refresh()->void:
	FieldUI.clear(rows)
	money_label.text="持有 %d 元"%money
	for tab in filters:FieldUI.style_button(tab,not show_catalog and (filters.size()==1 or tab.text==group_filter))
	FieldUI.style_button(catalog_tab,show_catalog)
	var q:=search.text.strip_edges()
	var stock:Array=evolution_catalog if show_catalog else goods
	for k in stock.size():
		var offer:Dictionary=stock[k]
		if not show_catalog and group_filter!="全部" and _group(offer)!=group_filter:continue
		var nm:=str(offer.name)
		var where:=str(locations.get(nm,""))
		var i:=int(local_by_name.get(nm,-1)) if show_catalog else k
		var description:=_describe(offer)
		if q!="" and not (nm+" "+description+" "+where).containsn(q):continue
		var total:=int(quantity.call(nm)) if quantity.is_valid() else 0
		var owned:bool=i>=0 and goods[i].get("owned",false)
		var price:=int(goods[i].price) if i>=0 else 0
		var label:="%d 元"%price if i>=0 else where+"有售"
		var b:=FieldUI.button("已拥有" if owned else label,order.bind(i))
		b.disabled=i<0 or owned or price>money or price<=0
		b.alignment=HORIZONTAL_ALIGNMENT_RIGHT
		b.set_meta("offer",i)
		b.accessibility_name="%s，%s，已有%d"%[nm,b.text,total]
		b.add_theme_stylebox_override("pressed",FieldUI.box(FieldUI.PALE,FieldUI.GREEN))
		b.add_theme_color_override("font_pressed_color",FieldUI.GREEN)
		b.add_theme_color_override("font_color",FieldUI.GREEN)
		b.add_theme_color_override("font_disabled_color",WARN if i>=0 and not owned else FieldUI.MUTED)
		for mode in ["normal","pressed","hover","disabled"]:b.get_theme_stylebox(mode).content_margin_right=12
		b.custom_minimum_size.y=58
		rows.add_child(b)
		FieldUI.place(b,_icon(offer),5,6,46,46)
		var name_tag:=FieldUI.label(nm,14 if nm.length()<14 else 12)
		name_tag.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		FieldUI.place(b,name_tag,55,3,210,25)
		FieldUI.place(b,FieldUI.label("已有 %d"%total,12,FieldUI.MUTED),271,3,86,25)
		var hint:=FieldUI.label(description,12,FieldUI.MUTED)
		hint.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		FieldUI.place(b,hint,55,29,290,24)
		var rule:=ColorRect.new()
		rule.color=FieldUI.LINE
		rule.mouse_filter=Control.MOUSE_FILTER_IGNORE
		FieldUI.place(b,rule,348,9,1,40)
	if rows.get_child_count()==0:rows.add_child(FieldUI.label("没有找到匹配的商品。",14,FieldUI.MUTED))

func _icon(offer:Dictionary)->TextureRect:
	var img:=FieldUI.inventory_icon(str(offer.name),icons)
	if not img.texture:
		img.free()
		var fallback:={"tm":"TM","held":"携带","berry":"橙橙果","evo":"火之石","heal":"伤药","ball":"精灵球"}
		return FieldUI.inventory_icon(str(fallback.get(offer.get("category",""),"其他")),icons)
	return img

func handle_back()->void:
	if working or is_queued_for_deletion():return
	if overlay:
		remove_child(overlay)
		overlay.queue_free()
		overlay=null
		changes.clear()
		selected=-1
		return
	hide()
	closed.emit()
	queue_free()

func order(i:int)->void:
	if overlay or working or is_queued_for_deletion() or i<0 or i>=goods.size():return
	var o:Dictionary=goods[i]
	var unit:=int(o.price)
	if o.get("owned",false) or unit<=0 or unit>money:return
	limit=1 if o.has("owned") else mini(99,floori(float(money)/unit))
	amount=1
	selected=i
	overlay=FieldUI.sheet(self,Color("#0b2233da"))
	var slip:=Panel.new()
	slip.add_theme_stylebox_override("panel",FieldUI.box(FieldUI.PAPER,FieldUI.LINE,10))
	FieldUI.place(overlay,slip,31,13,418,294)
	FieldUI.place(slip,_icon(o),15,8,55,55)
	var title:=FieldUI.label(o.name,17 if str(o.name).length()<16 else 14)
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	FieldUI.place(slip,title,83,5,319,30)
	FieldUI.place(slip,FieldUI.label("单价 %d 元　 已有 %d"%[unit,int(quantity.call(o.name))],13,FieldUI.MUTED),83,34,310,25)
	var desc:=_describe(o)
	FieldUI.place(slip,FieldUI.wrapped(desc,13,FieldUI.GREEN),17,62,384,45)
	counter=FieldUI.center(slip,"",22,FieldUI.INK,142,116,134,50)
	for j in 4:
		var btn:=FieldUI.button(["−10","−1","＋1","＋10"][j],change.bind([-10,-1,1,10][j]))
		changes.append(btn)
		FieldUI.place(slip,btn,[14,78,282,346][j],116,58,50)
	remaining=FieldUI.center(slip,"",14,FieldUI.INK,10,174,398,39)
	FieldUI.place(slip,FieldUI.button("取消",handle_back),14,227,127,51)
	purchase=FieldUI.button("",pay.bind(overlay),true)
	FieldUI.place(slip,purchase,154,227,250,51)
	change(0)

func change(delta:int)->void:
	if not overlay:return
	amount=clampi(amount+delta,1,limit)
	counter.text="× %d"%amount
	for i in 4:changes[i].disabled=amount==1 if i<2 else amount==limit
	var cost:=amount*int(goods[selected].price)
	remaining.text="持有 %d 元　　购买后 %d 元"%[money,money-cost]
	purchase.text="确认购买　%d 元"%cost

func pay(sheet:Control)->void:
	if not is_instance_valid(sheet) or overlay!=sheet or working:return
	var i:=selected
	var count:=amount
	handle_back()
	buy_many(i,count)

func buy_many(i:int,count:int)->void:
	if overlay or working or is_queued_for_deletion() or i<0 or i>=goods.size() or count<1 or count>99:return
	var offer:Dictionary=goods[i]
	if offer.get("owned",false) or (offer.has("owned") and count!=1):return
	working=true
	var cost:=count*int(offer.price)
	if cost>0 and cost<=money and sale.is_valid() and sale.call(i,count):
		money-=cost
		if offer.has("owned"):offer.owned=true
		tip.text="买了 %s × %d"%[offer.name,count]
		tip.add_theme_color_override("font_color",FieldUI.GREEN)
	else:
		tip.text="没有完成购买。请检查余额和库存。"
		tip.add_theme_color_override("font_color",WARN)
	working=false
	_refresh()

func _buy(i:int)->void:
	buy_many(i,1)
