extends "res://scenes/shop_ui.gd"
## Short stock lists keep the same transaction path as the other shops.
const UI=preload("res://core/field_ui.gd")
const DETAILS={
	"橙橙果":"回复 10 点 HP","桃桃果":"解除中毒","樱子果":"解除麻痹",
	"哞哞鲜奶":"回复 100 点 HP","美味之水":"回复 50 点 HP","劲爽汽水":"回复 60 点 HP","柠檬汁":"回复 80 点 HP",
	"元气粉":"回复 50 点 HP · 苦","万能粉":"解除异常状态 · 苦","元气根":"回复 200 点 HP · 苦",
}
const DISPLAY={
	"饮品师":["候诊区饮品","tea/tea","赶路前，把水壶装满吧。"],
	"牧场餐厅店员":["牧场餐厅","buns/stall","刚从牧场送来的鲜奶，冰着也好喝。"],
	"水上餐厅店员":["水上餐厅","juice/market_canopy","今天海面风小，在靠窗那桌坐坐吧。"],
	"果园阿姨":["树果园","fruit/stall","今天刚摘下来，带几颗路上吃吧。"],
	"卖水果的阿姨":["码头鲜果","fruit/stall","今天早上到的树果，带一颗在身上吧。"],
	"香料商":["可霓可药草摊","herbs/market_canopy","药草虽然苦，登山的时候很管用。"],
	"冷饮摊主":["皇家大道冷饮","juice/stall","看完比赛口渴了？这几瓶刚冰好。"],
}
var merchant:Dictionary
var quantity:Callable
var names:Dictionary

func handle_back()->void:
	if is_queued_for_deletion():return
	hide()
	closed.emit()
	queue_free()

func _build()->void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var addr:Array=DISPLAY[merchant.name]
	names=Data.load_json("res://content/ui_item_icons.json")
	var p:=UI.sheet(self)
	UI.header(p,addr[0],"",handle_back)
	money_label=UI.label("",15,UI.GREEN)
	money_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(p,money_label,286,4,176,40)
	var left:=Panel.new()
	left.add_theme_stylebox_override("panel",UI.box(UI.GREEN,UI.GREEN))
	UI.place(p,left,9,56,141,216)
	var awning:=UI.art("res://assets/street_layers/furnishings/"+addr[1]+".png")
	awning.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	UI.place(left,awning,8,12,125,78)
	var who:=UI.label(merchant.name,15,UI.SUN)
	who.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(left,who,0,93,141,30)
	var quote:=UI.wrapped(addr[2],13,UI.CARD)
	quote.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	UI.place(left,quote,16,131,111,78)
	rows=Control.new()
	UI.place(p,rows,159,56,312,216)
	tip=UI.label("轻触价格购买一份",13,UI.MUTED)
	UI.place(p,tip,15,278,450,33)
	_refresh()

func _refresh()->void:
	UI.clear(rows)
	money_label.text="持有 %d 元" % money
	for i in goods.size():
		var o:Dictionary=goods[i]
		var nm:String=o.name
		var card:=Panel.new()
		card.add_theme_stylebox_override("panel",UI.box(UI.CARD))
		UI.place(rows,card,0,i*74,312,68)
		UI.place(card,UI.inventory_icon(nm,names),5,10,48,48)
		UI.place(card,UI.label(nm,15),58,6,90,27)
		UI.place(card,UI.label("已有 %d"%int(quantity.call(nm)),11,UI.MUTED),146,8,66,24)
		UI.place(card,UI.label(DETAILS[nm],12,UI.MUTED),58,34,158,26)
		var price:=int(o.price)
		var buy:=UI.button("%d 元"%price,_buy.bind(i),true)
		buy.disabled=money<price
		buy.accessibility_name="买一份%s，%d元"%[nm,price]
		UI.place(card,buy,214,10,89,48)

func _buy(i:int)->void:
	if is_queued_for_deletion():return
	super._buy(i)
	tip.add_theme_color_override("font_color",UI.GREEN)
