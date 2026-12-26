extends "res://scenes/shop_ui.gd"
## Six products per page, fixed hit targets, exact quantities and a local
## selection without removing any goods from the shared regional list.
const UI=preload("res://core/field_ui.gd")
const TABS:=["推荐","补给","树果","进化","携带","属性","产地"]
const PER_PAGE:=6
var icons:Dictionary
var merchant:Dictionary
var title:=""
var quantity:Callable
var sale:Callable
var section:=0
var page:=0
var shelves:=[]
var tabs:=[]
var pager:Label
var left:Button
var right:Button
var overlay:Control
var selected:=-1
var amount:=0
var limit:=0
var counter:Label
var remaining:Label
var purchase:Button
var changes:=[]
var region_labels:={}
var working:=false

static func group(o:Dictionary)->int:
	match o.get("category",""):
		"evo":return 3
		"berry":return 2
		"held":
			if o.name.begins_with("存储碟") or o.name.ends_with("石板") or o.name.ends_with("卡带"):return 5
			return 4
		"tera":return 5
	return 1

func _build()->void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	icons=Data.load_json("res://content/ui_item_icons.json")
	for _j in TABS:shelves.append([])
	var index:={}
	for i in goods.size():
		index[goods[i].name]=i
		shelves[group(goods[i])].append(i)
	for key in merchant.get("shelf",["精灵球","伤药","超级球","好伤药","高级球","全复药"]):
		if index.has(key):shelves[0].append(index[key])
	if shelves[0].is_empty():shelves[0]=shelves[1].slice(0,PER_PAGE)
	for i in evolution_catalog.size():
		var row:Dictionary=evolution_catalog[i]
		if index.has(row.name):shelves[6].append(index[row.name])
		else:
			shelves[6].append(-1-i)
			var where:Dictionary=Data.travel_regions().get(str(row.get("region","")),{})
			region_labels[row.name]=str(where.get("name","异地"))
	var paper:=UI.sheet(self)
	UI.header(paper,title,"",handle_back)
	money_label=UI.label("",15,UI.GREEN)
	money_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(paper,money_label,281,4,180,40)
	for i in TABS.size():
		var tab:=UI.button(TABS[i],turn.bind(i,0),i==section)
		UI.place(paper,tab,10+66*i,51,62,37)
		tabs.append(tab)
	rows=Control.new()
	UI.place(paper,rows,10,93,460,173)
	left=UI.button("上一页",flip.bind(-1))
	right=UI.button("下一页",flip.bind(1))
	UI.place(paper,left,250,272,73,42)
	UI.place(paper,right,396,272,73,42)
	pager=UI.label("",13)
	pager.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(paper,pager,323,272,73,42)
	tip=UI.label("轻触价格，选择购买数量",12,UI.MUTED)
	UI.place(paper,tip,14,271,232,44)
	_refresh()

func flip(delta:int)->void:
	turn(section,page+delta)

func turn(which:int,n:int)->void:
	if overlay or working or is_queued_for_deletion():return
	section=which
	page=clampi(n,0,page_count()-1)
	tip.text="外地材料标出购买地区" if section==6 else "轻触价格，选择购买数量"
	tip.add_theme_color_override("font_color",UI.MUTED)
	_refresh()

func page_count()->int:
	return maxi(1,ceili(float(shelves[section].size())/PER_PAGE))

func _refresh()->void:
	UI.clear(rows)
	money_label.text="持有 %d 元"%money
	for i in tabs.size():
		UI.style_button(tabs[i],section==i)
		tabs[i].disabled=shelves[i].is_empty()
	pager.text="%d / %d"%[page+1,page_count()]
	left.disabled=page==0
	right.disabled=page>=page_count()-1
	for slot in PER_PAGE:
		var pos:=page*PER_PAGE+slot
		if pos>=shelves[section].size():break
		var i:int=shelves[section][pos]
		var o:Dictionary=goods[i] if i>=0 else evolution_catalog[-i-1]
		var nm:=str(o.name)
		var card:=Panel.new()
		card.add_theme_stylebox_override("panel",UI.box(UI.CARD))
		UI.place(rows,card,(slot%2)*232,floori(slot/2.)*59,228,55)
		UI.place(card,UI.inventory_icon(nm,icons),4,8,38,38)
		var caption:=UI.label(nm,12 if nm.length()>6 else 14)
		UI.place(card,caption,45,4,99,24)
		UI.place(card,UI.label("已有 %d"%int(quantity.call(nm)),12,UI.MUTED),45,28,99,22)
		if i<0:
			var location:=UI.label(region_labels[nm],13,UI.GREEN)
			location.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			UI.place(card,location,146,5,77,45)
		else:
			var cost:=int(o.price)
			var buy:=UI.button("%d 元"%cost,order.bind(i),true)
			buy.disabled=cost>money or o.get("owned",false)
			buy.accessibility_name="%s，单价%d元"%[nm,cost]
			buy.set_meta("offer",i)
			UI.place(card,buy,146,5,77,45)

func handle_back()->void:
	if working or is_queued_for_deletion():return
	if overlay:
		overlay.hide()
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
	if unit<=0 or unit>money:return
	limit=mini(99,floori(float(money)/unit))
	amount=1
	selected=i
	overlay=UI.sheet(self,Color("#0b2233da"))
	var slip:=Panel.new()
	slip.add_theme_stylebox_override("panel",UI.box(UI.PAPER,UI.LINE,10))
	UI.place(overlay,slip,38,31,404,258)
	UI.place(slip,UI.inventory_icon(o.name,icons),16,10,56,56)
	UI.place(slip,UI.label(o.name,19),84,5,261,33)
	UI.place(slip,UI.label("单价 %d 元　 已有 %d"%[unit,int(quantity.call(o.name))],13,UI.MUTED),84,36,270,25)
	counter=UI.label("",22)
	counter.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(slip,counter,142,78,120,52)
	for j in 4:
		var btn:=UI.button(["−10","−1","＋1","＋10"][j],change.bind([-10,-1,1,10][j]))
		changes.append(btn)
		UI.place(slip,btn,[14,77,269,332][j],78,58,52)
	remaining=UI.label("",14)
	remaining.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(slip,remaining,12,139,380,35)
	UI.place(slip,UI.button("取消",handle_back),14,189,127,52)
	purchase=UI.button("",pay,true)
	UI.place(slip,purchase,154,189,236,52)
	change(0)

func change(delta:int)->void:
	if not overlay:return
	amount=clampi(amount+delta,1,limit)
	counter.text="× %d"%amount
	for i in 4:changes[i].disabled=amount==1 if i<2 else amount==limit
	var cost:=amount*int(goods[selected].price)
	remaining.text="持有 %d 元　　购买后 %d 元"%[money,money-cost]
	purchase.text="确认购买　%d 元"%cost

func pay()->void:
	if not overlay or working:return
	var i:=selected
	var count:=amount
	handle_back()
	buy_many(i,count)

func buy_many(i:int,count:int)->void:
	if overlay or working or is_queued_for_deletion() or i<0 or i>=goods.size() or count<1 or count>99:return
	working=true
	var cost:=count*int(goods[i].price)
	if cost<=money and sale.call(i,count):
		money-=cost
		tip.text="买了 %s × %d"%[goods[i].name,count]
		tip.add_theme_color_override("font_color",UI.GREEN)
	else:
		tip.text="购买没有完成"
		tip.add_theme_color_override("font_color",WARN)
	working=false
	_refresh()

func _buy(i:int)->void:
	buy_many(i,1)
