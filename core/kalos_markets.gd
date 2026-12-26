extends RefCounted
## Two independent daily counters. There is no permanent drink item.
## Compute the exact change before taking berries, money or a daily turn.
const Orchard=preload("res://core/kalos_side_orchard.gd")
const Party=preload("res://core/party.gd")
const Growth=preload("res://core/growth.gd")
const STATS={"red":"atk","purple":"hp","pink":"spe","green":"spd","yellow":"def","blue":"spa"}
const COLORS={"red":"红","purple":"紫","pink":"粉","green":"绿","yellow":"黄","blue":"蓝"}
const BASIC=["cheri","leppa","chesto","pecha","rawst","aspear","oran"]
const SECOND=["occa","chople","haban","payapa","kasib","colbur","persim","lum","rindo","kebia","tanga","babiri","sitrus","wacan","shuca","charti","chilan","passho","yache","coba"]

static func balls()->Array:
	var result:=[]
	for name in ["先机球","潜水球","计时球","纪念球","治愈球","捕网球","巢穴球","黑暗球","重复球","豪华球"]:
		result.append({"name":name,"price":{"纪念球":200,"治愈球":300}.get(name,1000),"category":"ball"})
	return result

static func gift(g,day:String)->void:
	if g.save_data.get("kalos_ball_day","")==day:
		g._dialog(["今天的球已经送给你了。明天再来找我吧！"],"女学生")
		return
	var n:=1 if g.rng.randi_range(0,1) else 3
	var label:="豪华球" if n==1 else "治愈球"
	g._give_item(label,n,"ball")
	g.save_data.kalos_ball_day=day
	g._persist()
	g._dialog(["送给你%d个%s。%s"%[n,label,"和新伙伴快点成为朋友吧。" if n==1 else "收服时，球里的伙伴就会恢复体力。"]],"女学生")

static func group(berry:String)->int:
	return 1 if berry in BASIC else 2 if berry in SECOND else 3

static func drink(kind:String,amount:int)->Dictionary:
	var label:String={"shake":"缤纷冰沙","reset":"危险汤","soda":"奇迹汽水","ultra":"奇妙汽水"}.get(kind,"")
	var price:=amount*100
	if STATS.has(kind):label=COLORS[kind]+"色果汁"
	elif kind in ["soda","ultra"]:price=amount*10000
	return {"label":label,"kind":kind,"amount":amount,"price":price}

static func blend(a:String,b:String)->Dictionary:
	var berries:Dictionary=Orchard.data().berries
	if not berries.has(a) or not berries.has(b):return {}
	var pair:=[a,b]
	pair.sort()
	if pair==["kee","maranga"]:return drink("reset",0)
	if pair==["enigma","roseli"]:return drink("ultra",5)
	if pair==["lansat","starf"]:return drink("soda",3)
	var power:=group(a)+(0 if a==b else group(b))
	if berries[a][0]!=berries[b][0]:return drink("shake",[0,0,12,16,24,32,32][power])
	return drink(berries[a][0],[0,4,8,12,16,32,32][power])

static func effect(row:Dictionary)->String:
	var n:=int(row.amount)
	if row.kind=="shake":return "亲密度 +%d"%n
	if row.kind=="reset":return "清空全部基础点数"
	if STATS.has(row.kind):return "%s基础点数 +%d"%[Party.STAT_LABELS[STATS[row.kind]],n]
	return "等级 +%d（不会学招式或进化）"%n

static func todays_list(g,day:String)->Array:
	var stock:Dictionary=g.save_data.get("kalos_juice_stock",{})
	if stock.get("day","")==day:return stock.items
	var style:=int(g.save_data.get("kalos_style",0))
	var rng:RandomNumberGenerator=g.rng
	var items:=[drink("shake",rng.randi_range(1,clampi(2+style/25,2,10))*10)]
	if style>=25:
		var color:String=COLORS.keys()[rng.randi_range(0,5)]
		items.append(drink(color,rng.randi_range(1,clampi(2+style/30,2,8))*4))
	if style>=90:
		if style>=255 and rng.randi_range(0,1):items.append(drink("ultra",rng.randi_range(4,5)))
		else:items.append(drink("soda",rng.randi_range(1,3)))
	g.save_data.kalos_juice_stock={"day":day,"items":items}
	g._persist()
	return items

static func active(mon:Dictionary)->bool:
	return int(mon.get("species_id",0))>0 and not mon.get("egg",false)

static func effort_sum(mon:Dictionary)->int:
	var sum:=0
	for val in mon.get("effort",{}).values():sum+=int(val)
	return sum

static func available(mon:Dictionary,row:Dictionary)->int:
	if not active(mon):return 0
	var n:=int(row.amount)
	match str(row.kind):
		"reset":return effort_sum(mon)
		"shake":return maxi(0,mini(n,255-int(mon.get("friendship",70))))
		"ultra","soda":return maxi(0,mini(n,Growth.MAX_LEVEL-int(mon.level)))
		_:
			var stat:String=STATS[row.kind]
			var room:=mini(252-int(mon.get("effort",{}).get(stat,0)),510-effort_sum(mon))
			return maxi(0,mini(n,room))

static func apply(g,mon:Dictionary,row:Dictionary,n:int)->String:
	var result:=""
	match str(row.kind):
		"reset":
			mon.effort={}
			result="全部基础点数已归零"
		"shake":
			mon.friendship=int(mon.get("friendship",70))+n
			result="亲密度上升了 %d 点"%n
		"ultra","soda":
			# Soda jumps to the target level without triggering a move or evolution.
			var data=g.get_node("/root/Data")
			var growth:String=data.species_of(int(mon.species_id)).get("growth","medium_fast")
			mon.level=int(mon.level)+n
			mon.exp=Growth.exp_for_level(int(mon.level),growth)
			result="升到了 Lv.%d"%int(mon.level)
		_:
			var stat:String=STATS[row.kind]
			var values:Dictionary=mon.get_or_add("effort",{})
			values[stat]=int(values.get(stat,0))+n
			mon.friendship=mini(255,int(mon.get("friendship",70))+4)
			result="%s基础点数增加了 %d 点"%[Party.STAT_LABELS[stat],n]
	Party.recalc(mon,true)
	return result

static func serve(g,mon:Dictionary,row:Dictionary,ingredients:Array,day:String)->void:
	var counter:="ready" if ingredients.is_empty() else "blend"
	var used:Dictionary=g.save_data.get_or_add("kalos_juice_days",{})
	if used.get(counter,"")==day or day!=Time.get_date_string_from_system():
		g._dialog(["今天的菜单已变动，请重新点单。"])
		return
	var n:=available(mon,row)
	if n<=0:
		g._dialog(["这杯对它已经没有效果了。"])
		return
	if ingredients.is_empty():
		if int(g.save_data.money)<int(row.price):
			g._dialog(["钱不够。"])
			return
		g.save_data.money-=int(row.price)
	else:
		for key in ingredients:
			if g._bag_count(Orchard.label(g,key))<ingredients.count(key):
				g._dialog(["包里的树果不够了。"])
				return
		for key in ingredients:g._consume_item(Orchard.label(g,key))
	var result:=apply(g,mon,row,n)
	used[counter]=day
	g.save_data.kalos_style=mini(255,int(g.save_data.get("kalos_style",0))+1)
	g._persist()
	g._dialog(["%s喝下了%s，%s。"%[mon.name,row.label,result]])

static func offer(g,row:Dictionary,ingredients:Array,day:String)->void:
	var slots:=[]
	var labels:=[]
	for slot in g.save_data.party.size():
		var mon=g.save_data.party[slot]
		if not mon is Dictionary:continue
		var n:=available(mon,row)
		if n==0:continue
		labels.append("%02d　%s　Lv.%d　%s"%[slot+1,mon.name,mon.level,"清除 %d 点"%n if row.kind=="reset" else "+%d"%n])
		slots.append(slot)
	if slots.is_empty():
		g._dialog(["没有能喝下这杯%s的伙伴。没有扣除费用或树果。"%row.label])
		return
	g._pick("%s · %s"%[row.label,effect(row)],labels,func(i):
		var mon:Dictionary=g.save_data.party[slots[i]]
		var bill:String="¥%d"%int(row.price) if ingredients.is_empty() else "＋".join(ingredients.map(func(k):return Orchard.label(g,k)))
		var options:=["给%s喝　%s"%[mon.name,bill],"先不喝"]
		g._pick("%s · %s"%[row.label,effect(row)],options,func(j):
			if j==0:serve(g,mon,row,ingredients,day)))

static func select_berry(g,day:String,first:="")->void:
	var items:=[]
	var options:=[]
	for key in Orchard.owned(g):
		var count:int=g._bag_count(Orchard.label(g,key))-int(first==key)
		if count<=0 or key in items:continue
		items.append(key)
		var color:String=Orchard.data().berries[key][0]
		var hint:String=COLORS[color]+"色・"+str(group(key))+"组"
		if first!="":
			var preview:=blend(first,key)
			hint=preview.label+" · "+effect(preview)
		options.append("%s ×%d　%s"%[Orchard.label(g,key),count,hint])
	if items.is_empty():
		g._dialog(["带两颗树果来，我就能帮你调一杯。两颗相同的树果也可以。"],"调配师")
		return
	var title:="第一颗 · 同色加基础点数，异色加亲密度" if first=="" else "已经选了%s，另一颗呢？"%Orchard.label(g,first)
	g._pick(title,options,func(i):
		if first=="":select_berry(g,day,items[i])
		else:offer(g,blend(first,items[i]),[first,items[i]],day))

static func talk(g,service:String)->void:
	var today:=Time.get_date_string_from_system()
	if service=="gift":
		gift(g,today)
		return
	var used:Dictionary=g.save_data.get("kalos_juice_days",{})
	if used.get(service,"")==today:
		var other:="blend" if service=="ready" else "ready"
		var hint:="明天再见。" if used.get(other,"")==today else ("今天还能在右边调一杯。" if other=="blend" else "左边还有现成果汁。")
		g._dialog(["这个柜台今天已经招待过你了。"+hint])
		return
	if service=="blend":
		select_berry(g,today)
		return
	var stock:=todays_list(g,today)
	var labels:=stock.map(func(r):return "%s　%s　¥%d"%[r.label,effect(r),int(r.price)])
	g._pick("今日果汁 · 买好后当场饮用",labels,func(i):offer(g,stock[i],[],today))
