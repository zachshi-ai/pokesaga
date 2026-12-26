extends RefCounted
## Shared public counters in the department store and the resort.
const FR:=preload("res://core/frlg_sidequests.gd")
const Lodge:=preload("res://core/sinnoh_villa.gd")
const DIRECTORY:=["1F　旅行用品","2F　训练用品、宝可表","3F　招式学习器","4F　家居陈列","5F　休息区、自动售货机","B1F　树果、宝芬、釜炎仙贝"]

static func snack(g,rows:Array,speaker:String)->void:
	var labels:Array=rows.map(func(r):return "%s　₽%d"%[r[0],r[1]])
	g._pick("%s　持有 ₽%d"%[speaker,int(g.save_data.get("money",0))],labels,func(i):
		var name:String=rows[i][0]
		var cost:=int(rows[i][1])
		if int(g.save_data.get("money",0))<cost:
			FR.say(g,"钱不够了。",speaker)
			return
		g.save_data.money-=cost
		g._give_item(name,1,"heal")
		g._persist()
		g._show_toast("获得%s ×1"%name))

static func catalogue(g,large:bool)->void:
	var labels:Array=[]
	var selected:Array=[]
	var deed:=bool(g._flags().get("s_villa_deed",false))
	var owned:Dictionary=g._flags().get("s_villa_furniture",{})
	var furniture:=["table","big_sofa","small_sofa","bed","night_table","bookshelf","rack","pc_desk","guest_set","piano"]
	for key in Lodge.data():
		if large!=furniture.has(key):continue
		var item:Dictionary=Lodge.data()[key]
		selected.append(key)
		var price:="免费" if int(item.price)==0 else "₽%d"%int(item.price)
		if owned.has(key):price="已送达"
		elif deed and not Lodge.available(g,key):price="待入荷"
		labels.append("%s　%s"%[item.name,price])
	g._pick("名胜区别墅　"+("桌椅与大件" if large else "摆件与电器"),labels,func(i):
		var key:String=selected[i]
		var title:String=Lodge.data()[key].name
		if owned.has(key):FR.say(g,"已经送到你的别墅了。",title)
		elif not deed:FR.say(g,"这里陈列的是样品。成为名胜区的别墅主人后，就能在家里订购。",title)
		elif not Lodge.available(g,key):FR.say(g,"这件展品暂时缺货。到货时，别墅里的订单会更新。",title)
		elif owned.is_empty():FR.say(g,"先在别墅里订下免费的桌子，就能挑选其他家具了。",title)
		else:FR.say(g,"请用名胜区别墅里的订单选购。我们会把它送到家里。",title))

static func counter(g)->void:
	var n:=int(g.save_data.get("s_count_taps",0))
	g._pick("计数器　%04d"%n,["加一","清零","收起"],func(i):
		if i==0:
			g.save_data.s_count_taps=(n+1)%10000
			counter(g)
		elif i==1:
			g._pick("从零开始计数吗？",["清零","保留"],func(j):
				if j==0:g.save_data.s_count_taps=0
				counter(g),func():counter(g))
		else:g._persist(),func():g._persist())

static func spa(g)->void:
	var today:=Time.get_date_string_from_system()
	if g._flags().get("s_resort_spa","")==today:
		FR.say(g,"今天的护理已经结束啦。明天再带伙伴过来吧。","护理师")
		return
	FR.pick_party(g,"让谁放松一下？",func(m):return not m.get("egg",false),func(slot):
		var m:Dictionary=g.save_data.party[slot]
		var points:=int(m.get("friendship",70))
		m.friendship=mini(255,points+(30 if points<100 else (10 if points<200 else 5)))
		g._flags().s_resort_spa=today
		g._persist()
		FR.say(g,"%s伸了个懒腰，紧紧靠在你身旁。"%m.name,"护理师"))

static func visit(g,side,script:String)->bool:
	if script.begins_with("VeilstoneStore") and (script.ends_with("_Directory") or script.get_slice("_",1).begins_with("Attendant")):
		g._dialog(DIRECTORY,"帷幕百货公司")
		return true
	if script.begins_with("ResortAreaRibbonSyndicate2F_Receptionist"):
		spa(g)
		return true
	match script:
		"JubilifeTVElevator_Receptionist","ResortAreaRibbonSyndicateElevator_Receptionist","VeilstoneStoreElevator_Receptionist":g._open_elevator()
		"VistaLighthouse_Binoculars":FR.say(g,"沿着北边的水路望去，白色的瀑布旁有一条小径，通往青灰色的山崖。山的另一边就是宝可梦联盟。","望远镜")
		"VeilstoneStore1F_BgSign":FR.say(g,"中庭的扶梯靠右上楼，靠左下楼。电梯在楼层牌右边。","楼层指引")
		"VeilstoneStore4F_TopDecorVendor":catalogue(g,true)
		"VeilstoneStore4F_BottomDecorVendor":catalogue(g,false)
		"VeilstoneStore5F_VendingMachine":snack(g,FR.DRINKS,"自动售货机")
		"VeilstoneStoreB1F_LavaCookieVendor":snack(g,[[side.item_name("LAVA_COOKIE"),200]],"小吃柜台")
		"VeilstoneStoreB1F_RageCandyBarVendor":FR.say(g,"这批愤怒馒头卖完了。想给伙伴解除异常状态的话，看看旁边的釜炎仙贝吧。","点心师")
		"VeilstoneStore2F_PoketchVendor":
			if not g._flags().get("s_poketch",false):FR.say(g,"带上宝可表再来，给你装一个计数器。","宝可表专柜")
			else:
				var apps:Array=g.save_data.get_or_add("s_apps",[])
				if not apps.has("计数器"):
					apps.append("计数器")
					g._persist()
					FR.say(g,"给你的宝可表装上计数器了！每按一下就能数一次。","宝可表专柜")
				else:counter(g)
		_:return false
	return true
