extends RefCounted
## Local shop, service and daily schedules. The caller supplies the Platinum item catalogue.
const Party:=preload("res://core/party.gd")
const FR:=preload("res://core/frlg_sidequests.gd")
const LABELS:={"heart":"爱心","star":"星星","fire":"火焰","ele":"电光","line":"线条","song":"音符","party":"彩纸","smoke":"烟雾","flower":"花朵","bubble":"泡泡","foamy":"泡沫","confetti":"彩纸"}
const WEEK:=["SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"]
const DAY_RIBBONS:=["微笑奖章","警戒奖章","惊吓奖章","沮丧奖章","疏忽奖章","放松奖章","睡懒觉奖章"]

static func badges(f: Dictionary) -> int:
	var count:=0
	for i in 8:
		if f.get("s_badge_%d"%(i+1),false):count+=1
	return count

static func goods(side,script: String,flags: Dictionary) -> Array:
	var data: Dictionary=side.data()
	var id:=str(data.sellers.get(script,""))
	var keys: Array=[]
	if id=="common":
		var rank:=int([1,2,2,3,3,4,4,5,6][badges(flags)])
		for row in data.shops.common:
			if int(row[1])<=rank:keys.append(row[0])
	elif id!="":keys=data.shops[id]
	return keys

static func shop(g,side,script: String) -> void:
	var keys:=goods(side,script,g._flags())
	var labels: Array=[]
	for key in keys:labels.append("%s    ₽%d"%[side.item_name(key),int(side.data().prices[key])])
	labels.append_array(["进化材料产地","离开商店"])
	g._pick("特产柜台" if side.data().sellers[script]!="common" else "友好商店 · ₽%d"%int(g.save_data.get("money",0)),labels,func(i):
		if i==keys.size():
			g._open_shop()
			var panel=g.menu_layer.get_child(-1)
			for button in panel.find_children("*","Button",true,false):
				if button.text=="进化材料产地":
					button.button_pressed=true
					break
			return
		if i>=keys.size():return
		var key:=str(keys[i])
		var price:=int(side.data().prices[key])
		var max_count:=mini(99,int(g.save_data.get("money",0))/maxi(1,price))
		if max_count==0:
			FR.say(g,"钱不够。","店员")
			return
		var counts:=[1]
		for n in [5,10]:
			if max_count>=n:counts.append(n)
		if max_count>10:counts.append(max_count)
		var amounts: Array=counts.map(func(n):return "%d 件    ₽%d"%[n,n*price])
		amounts.append("取消")
		g._pick("购买"+side.item_name(key),amounts,func(j):
			if j>=counts.size():return
			var count:=int(counts[j])
			if int(g.save_data.money)<price*count:return
			g.save_data.money-=price*count
			side.give(g,key,count)
			if key=="POKE_BALL" and count>=10:side.give(g,"PREMIER_BALL")
			g._persist()
			g._show_toast("获得%s ×%d"%[side.item_name(key),count])))

static func first(g) -> Dictionary:
	for mon in g.save_data.get("party",[]):
		if mon is Dictionary and not mon.is_empty():return mon
	return {}

static func types_of_ribbons(g) -> int:
	var types: Dictionary={}
	for mon in g.save_data.get("party",[]):
		if not mon is Dictionary:continue
		for k in mon.get("sinnoh_awards",[]):types[k]=true
		for category in mon.get("sinnoh_ribbons",{}):
			for rank in int(mon.sinnoh_ribbons[category]):types["contest_%s_%d"%[category,rank]]=true
	return types.size()

static func ribbon(g,mon: Dictionary,name: String,speaker: String):
	var awards: Array=mon.get_or_add("sinnoh_awards",[])
	if awards.has(name):
		FR.say(g,"%s已经佩戴着%s。"%[mon.name,name],speaker)
		return
	awards.append(name)
	g._persist()
	FR.say(g,"%s获得了%s。"%[mon.name,name],speaker)

static func ribbon_shop(g):
	var mon:=first(g)
	if mon.is_empty():return
	var options: Array=[]
	var names: Array=[]
	var prices: Array=[]
	for pair in [["华丽奖章",10000],["高级奖章",100000],["顶级华丽奖章",999999]]:
		if not mon.get("sinnoh_awards",[]).has(pair[0]):
			options.append("%s    ₽%d"%pair)
			names.append(pair[0])
			prices.append(pair[1])
	options.append("离开")
	g._pick("奖章联合组织",options,func(i):
		if i>=names.size():return
		if int(g.save_data.get("money",0))<int(prices[i]):FR.say(g,"你的钱还不够。","柜员")
		else:
			g.save_data.money-=int(prices[i])
			ribbon(g,mon,names[i],"柜员"))

static func news(g,side) -> void:
	var state: Dictionary=g.save_data.get_or_add("s_press",{})
	var today:=Time.get_date_string_from_system()
	if state.get("day","")!=today:
		var seen: Array=g.save_data.get("dex",{}).get("seen",[]).filter(func(id):return int(id)>0 and int(id)<=493)
		if seen.is_empty():
			FR.say(g,"先记录一些宝可梦，再来看看征稿。","神奥新闻社")
			return
		state.day=today
		state.species=int(seen[g.rng.randi_range(0,seen.size()-1)])
		state.done=false
		g._persist()
		FR.say(g,"今天的稿件需要%s的照片。今天之内带它来新闻社吧！"%Data.species_of(int(state.species)).name,"神奥新闻社")
	elif state.get("done",false):FR.say(g,"今天的稿件已经发出了。明天再来吧。","神奥新闻社")
	elif not side.with_species(g,int(state.species)):FR.say(g,"我们在等%s的照片。"%Data.species_of(int(state.species)).name,"神奥新闻社")
	else:
		var balls:=["ULTRA_BALL","GREAT_BALL","POKE_BALL","NET_BALL","DIVE_BALL","NEST_BALL","REPEAT_BALL","TIMER_BALL","LUXURY_BALL","DUSK_BALL","HEAL_BALL","QUICK_BALL"]
		var key:=str(balls[g.rng.randi_range(0,balls.size()-1)])
		side.give(g,key,3)
		side.give(g,"HEART_SCALE")
		state.done=true
		g._persist()
		FR.say(g,"照片拍好了！请收下%s ×3 和心之鳞片。"%side.item_name(key),"神奥新闻社")

static func unown_seen(save: Dictionary) -> Dictionary:
	var forms: Dictionary={}
	for key in save.get("dex_variants",{}):
		var parts:=str(key).split("|",true)
		if parts.size()<4 or parts[0]!="201":continue
		var letter:=str(parts[1]).trim_prefix("UNOWN_")
		if letter.is_empty():letter="A"
		forms[letter]=true
	return forms

static func trader(g,side) -> void:
	var case_name: String=side.item_name("SEAL_CASE")
	if not side.has(g,case_name):
		FR.say(g,"先向我妈妈领取贴纸盒吧。","随意镇的男孩")
		return
	FR.pick_party(g,"给他看哪只未知图腾？",func(mon):return int(mon.species_id)==201,func(slot):
		var mon: Dictionary=g.save_data.party[slot]
		var letter:=str(mon.get("form","")).trim_prefix("UNOWN_")
		if letter.is_empty():letter="A"
		var seals: Dictionary=g.save_data.get_or_add("sinnoh_seals",{})
		var key:="LETTER_"+letter
		seals[key]=mini(99,int(seals.get(key,0))+10)
		g._persist()
		FR.say(g,"这种未知图腾真有意思！给你同样形状的字母贴纸 ×10。","随意镇的男孩"))

static func seal_name(key: String) -> String:
	if key.begins_with("LETTER_"):
		var letter:=key.trim_prefix("LETTER_")
		return "字母贴纸 "+("!" if letter=="EXCLAMATION" else "?" if letter=="QUESTION" else letter)
	var bits:=key.split("_SEAL_")
	return str(LABELS.get(bits[0].to_lower(),bits[0]))+"贴纸 "+str(bits[-1])

static func seals_shop(g,side) -> void:
	if not side.has(g,side.item_name("SEAL_CASE")):
		FR.say(g,"需要先在随意镇领取贴纸盒。","贴纸摊")
		return
	var today: Array=side.data().shops.seals[WEEK[int(Time.get_date_dict_from_system().weekday)]]
	var options:=today.map(func(k):return "%s    ₽%d"%[seal_name(k),int(side.data().seal_prices.get(k,50))])
	options.append("离开")
	g._pick("滨海市场 · 今日贴纸",options,func(i):
		if i>=today.size():return
		var key:=str(today[i])
		var cost:=int(side.data().seal_prices.get(key,50))
		var stock: Dictionary=g.save_data.get_or_add("sinnoh_seals",{})
		if int(g.save_data.get("money",0))<cost or int(stock.get(key,0))>=99:
			FR.say(g,"请确认余额与贴纸盒的容量。","贴纸摊")
			return
		g.save_data.money-=cost
		stock[key]=int(stock.get(key,0))+1
		g._persist()
		g._show_toast("获得了"+seal_name(key)))

static func seals_case(g) -> void:
	var stock: Dictionary=g.save_data.get("sinnoh_seals",{})
	FR.pick_party(g,"给哪只伙伴装饰球壳？",func(_mon):return true,func(slot):
		var mon: Dictionary=g.save_data.party[slot]
		var keys:=stock.keys().filter(func(k):return int(stock[k])>0)
		var options:=keys.map(func(k):return "%s  ×%d"%[seal_name(k),int(stock[k])])
		options.append("取下所有贴纸")
		options.append("完成")
		g._pick("球壳上的贴纸  %d／8"%mon.get("s_capsule",[]).size(),options,func(i):
			var capsule: Array=mon.get_or_add("s_capsule",[])
			if i==keys.size():
				for k in capsule:stock[k]=int(stock.get(k,0))+1
				capsule.clear()
			elif i<keys.size() and capsule.size()<8:
				stock[keys[i]]=int(stock[keys[i]])-1
				capsule.append(keys[i])
			g._persist()))

static func settings(g,side,name: String) -> bool:
	if name=="贴纸盒":
		seals_case(g)
		return true
	if name!="宝可表":return false
	var apps: Array=g.save_data.get("s_apps",[])
	var options:=["数字时钟","计步器","队伍状态"]
	options.append_array(apps)
	options.append("关闭")
	g._pick("宝可表",options,func(i):app_open(g,str(options[i])))
	return true

static func app_open(g,app: String):
	match app:
		"培育屋查看器": FR.say(g,preload("res://core/sinnoh_day_care.gd").report(g),app)
		"数字时钟":
			var t:=Time.get_time_dict_from_system()
			FR.say(g,"%02d:%02d:%02d"%[int(t.hour),int(t.minute),int(t.second)],app)
		"计数器":preload("res://core/platinum_arcade_shops.gd").counter(g)
		"计步器":FR.say(g,"已记录 %d 步。"%int(g.save_data.get("s_pedometer",0)),app)
		"队伍状态":
			var labels: Array=[]
			for mon in g.save_data.party:
				if mon is Dictionary and not mon.is_empty():labels.append("%s    HP %d／%d"%[mon.name,int(mon.hp),int(mon.max_hp)])
			if not labels.is_empty():g._dialog(labels,app)
		"标记地图":
			var lines: Array=[str(g.world.map_data.name)]
			for id in g.save_data.get("sinnoh_roamers",{}):lines.append("%s   %d 号道路"%[Data.species_of(int(id)).name,int(g.save_data.sinnoh_roamers[id].route)])
			g._dialog(lines,app)
		"备忘录":
			var memo: Array=g.save_data.get_or_add("s_memo",[])
			g._pick("记下地点",["记录当前位置"]+memo+["清空备忘录"],func(n):
				if n==0:
					var marker:="%s (%d,%d)"%[g.world.map_data.name,g.world.player_pos.x,g.world.player_pos.y]
					if not memo.has(marker):memo.append(marker)
				elif n>memo.size():memo.clear()
				g._persist())
		"招式相性":
			FR.pick_party(g,"查看哪只伙伴的属性？",func(_m):return true,func(slot):
				var mon: Dictionary=g.save_data.party[slot]
				var options2: Array=[]
				for mv in mon.moves:options2.append(str(Data.move_of(int(mv)).name))
				g._pick("招式属性",options2,func(n):
					var mv: Dictionary=Data.move_of(int(mon.moves[n]))
					FR.say(g,"%s    %s    威力 %d"%[mv.name,Data.type_name(mv.type),int(mv.get("power",0))],app)))
		"通信搜寻":
			FR.say(g,"附近没有正在进行本地通信的玩家。",app)

static func shelter(g,who:String)->void:
	var prompt=g._dialog(["外面不好走，要和伙伴在这儿歇一会儿吗？"],who)
	prompt.ask("休息","继续赶路")
	prompt.answered.connect(func(stay:bool):
		if stay:
			g._heal_party()
			g._dialog(["大家都恢复精神了。"],who))

static func board(g,side,place:String)->void:
	var options:Array=[]
	var inventory:=PackedStringArray()
	for key in ["RED_SHARD","BLUE_SHARD","YELLOW_SHARD","GREEN_SHARD"]:
		inventory.append(str(g._bag_count(side.item_name(key))))
	for id in side.data().tutors:
		var entry:Dictionary=side.data().tutors[id]
		if entry.location!=place:continue
		var costs:=PackedStringArray()
		for c in entry.shards:costs.append(str(int(c)))
		options.append("%s　%s"%[Data.move_of(int(id)).name," / ".join(costs)])
	options.append("收起价目表")
	g._pick("红 / 蓝 / 黄 / 绿　持有 "+" / ".join(inventory),options,func(i):
		if i+1<options.size():FR.say(g,"请带上这些碎片，和屋里的招式老师交谈。","教学价目表"))

const GALLERY := [
	["黑金","瓢太","石炭","沿着运煤车的轨道下到坑底，才见到那顶红色的安全帽。"],
	["百代","菜种","森林","转动花钟，花圃间的小桥就接到了一起。"],
	["家缘","梅丽莎","遗迹","黑暗中找到地板上的记号，才能选对那扇门。"],
	["帷幕","阿李","圆石","拳击袋荡过木板，露出了最后一段路。"],
	["野原","吉宪","沼泽","水位一涨，池底的浮板就成了桥。"],
	["水脉","东瓜","矿山","踏上升降台，脚下的钢架一层层远去。"],
	["雪峰","小菘","冰河","从高处滑下，拦路的雪球一个接一个碎开。"],
	["滨海","电次","灯塔","齿轮咬合的那一刻，脚下的路转向了馆主。"]
]

static func gallery(g,i:int)->void:
	var row:Array=GALLERY[i-1]
	var title:="%s道馆　%s"%[row[0],row[1]]
	var f:Dictionary=g._flags()
	var words:="石刻上留着一处凹槽。还没得到%s徽章。"%row[2]
	if f.get("s_badge_%d"%i,false):
		words="第%d枚　%s徽章\n%s"%[i,row[2],row[3]]
	FR.say(g,words,title)

static func talk(g,side,script: String) -> bool:
	if script=="PokemonLeague_Statue":
		var n:=badges(g._flags())
		var text:="上方的瀑布通往联盟。沿东西两边的回廊，能看到八座道馆的石刻。"
		if g.world.player_pos.y<26:
			text="西廊从黑金到帷幕，东廊从野原到滨海。已经点亮了%d座石刻。"%n
		FR.say(g,text,"胜利杯")
		return true
	if script=="PokemonLeague_SignboardVictoryRoad":
		FR.say(g,"北边的石拱门通往冠军之路。左边的红顶小屋可以让队伍休息。","冠军之路南口")
		return true
	if script=="PokemonLeague_ArrowSignpostPokemonleague":
		FR.say(g,"往北从石阶下水，越过瀑布就是联盟。往东回冠军之路。","冠军之路北口")
		return true
	if preload("res://core/sinnoh_frontier.gd").kiosk(g,script):return true
	if not script.is_empty() and preload("res://core/platinum_exhibits.gd").visit(g,side,script):return true
	if script.begins_with("JubilifeTV") and preload("res://core/platinum_studios.gd").visit(g,side,script):return true
	if preload("res://core/platinum_arcade_shops.gd").visit(g,side,script):return true
	if side.data().sellers.has(script):
		shop(g,side,script)
		return true
	var mon:=first(g)
	match script:
		"TeamGalacticEternaBuilding1F_WallBlockingRotomsRoom":
			FR.say(g,"墙缝里藏着一个钥匙孔。百代市商店的配送员好像收到了特别的包裹。","暗门")
		"EternaGym_GymGuide":FR.say(g,"每当你战胜一位训练家，花钟的木桥就会转动。顺着桥面上的箭头走吧。","道馆向导")
		"SunyshoreGymRoom1_GymGuide":
			FR.say(g,"踩中蓝色开关，齿轮顺时针转一格。绿色反着转，黄色转半圈。\n如果桥没接上，可以用入口旁带弯箭头的手轮复位。","道馆向导")
		"SunyshoreGym_Rewind","SunyshoreGym_Return":
			var north:=script.ends_with("Return")
			var prompt=g._dialog(["接通回程的桥吗？" if north else "要把这间屋的齿轮转回起点吗？"],"手轮")
			prompt.ask("转动手轮","保持原样")
			prompt.answered.connect(func(yes:bool):
				if yes:
					preload("res://core/platinum_gym.gd").state(g.world).rotation=2 if north else 0
					g.world._rebuild()
					g._persist())
		"CanalaveGym_GymGuide":
			FR.say(g,"绿箭头往上，红箭头往下。黄箭头的平板会沿着钢索横渡井道。\n留意墙上的灯，亮几盏就是第几层。","道馆向导")
		"VeilstoneGym_GymGuide":
			FR.say(g,"先站在右边那个红沙袋的左侧，面朝它按 A。\n沙袋沿着轨道冲出去，撞散轮胎就能开路。看袋上的黄箭头，有些能换个方向再打。","道馆向导")
		"VeilstoneGym_LeftPoster":FR.say(g,"先找准站位。脚下站稳了，再朝箭头的方向出拳！","训练海报")
		"VeilstoneGym_MiddlePoster":FR.say(g,"一招一式，都从每天的练习开始。","训练海报")
		"VeilstoneGym_RightPoster":FR.say(g,"急着回去的话，试试右侧那条长轨道。","训练海报")
		"SnowpointGym_GymGuide":
			FR.say(g,"踏上浅蓝色的冰面，就会一直滑到下一块防滑垫。\n借着滑行的冲劲撞碎雪球吧。直接走过去是推不动的。","道馆向导")
		"PastoriaGym_GymGuide":
			FR.say(g,"看浮桥两头的小灯。黄灯一格是低水位，绿灯两格是中水位，蓝灯三格是高水位。\n先往左踩黄色开关。西侧窄道只能往下回入口。","道馆向导")
		"HearthomeGym_Bypass":FR.say(g,"拿到遗迹徽章后，这条捷径就会开放。先从大厅正门进去，找出和地面光纹一样的门。","剧场护栏")
		"GalacticHQ4F_SafetyRail":FR.say(g,"实验室仍在运转。紧急出口暂时封闭。","安全栅")
		"GalacticHQ2F_Bed":shelter(g,"银河队休息室")
		"GalacticHQ2F_BgSignNapRoom":FR.say(g,"休息室。请轮班休息，用完把床铺整理好。","值班表")
		"GalacticHQ2F_BgSignTVRoom":FR.say(g,"直播室。演说期间，所有人去北边的传送台集合。","通知")
		"GalacticHQ1F_Door","GalacticHQ3F_Door","GalacticHQ4F_Door","GalacticHQB2F_Door","VeilstoneCityGalacticWarehouse_GalacticHQDoor":
			var hint:="需要银河队钥匙。仓库后面有一条地下通道。"
			if script.begins_with("Veilstone"):hint="仓库上了锁。等帅哥带来仓库钥匙。"
			elif script=="GalacticHQ4F_Door":hint="演说还没结束。先去二楼东边的传送台找帅哥。"
			FR.say(g,hint,"电子门")
		"Platinum_StoragePC":g._open_pc()
		"GrandLakeRoute213Lobby_AceTrainerF":shelter(g,"湖畔酒店")
		"GrandLakeRoute213Lobby_Looker":FR.say(g,"问过警卫了。那家伙从北门跑了出去，正朝立志湖的方向逃！","帅哥")
		"GrandLakeRoute213Lobby_Policeman":FR.say(g,"北门外就是湖畔的客房区。这边的南门下去通向沙滩。","警卫")
		"Cafe_Waitress":preload("res://core/platinum_arcade_shops.gd").snack(g,[["哞哞鲜奶",500]],"咖啡馆")
		"Cafe_Rancher":FR.say(g,"牧场的牛奶刚刚送到，来一瓶吗？柜台在右边。","牧场主")
		"PokemonMansionMaidsRoom_Bed":shelter(g,"休息室")
		"PokemonMansionOffice_Statue":FR.say(g,"底座上刻着一行字，愿后院四季常青。","铜像")
		"PokemonMansion_MaidWest":FR.say(g,"这一排有三间休息室。中间的门通向我的房间，累了可以歇歇。","女仆")
		"RotomsRoom_MysteriousNotebook":FR.say(g,"试着让洛托姆进入家电。每台机器能用的招式都不同。","神秘的笔记")
		"RotomsRoom_OldNotebook":FR.say(g,"想让洛托姆出来，就再调查一次相同的家电。","旧笔记")
		"CelesticTownCave_Painting":FR.say(g,"三道细小的光芒，围着中央的星纹连成了一圈。","壁画")
		"Contests_ReceptionistLinkContest":FR.say(g,"这边是通信柜台。今天个人赛在中间的柜台报名，练习请去右手边。","接待员")
		"Contests_LinkContestRecordsDisplay":preload("res://core/platinum_studios.gd").records(g,side,"GlobalRankingRoom_RecordMachineContests")
		"Route205House_PokefanF":shelter(g,"房主")
		"Route216House_Bed","Shelter_Bed":shelter(g,"休息床")
		"Route216House_Hiker":FR.say(g,"围炉边烤一烤吧。要睡一会儿的话，右下角那张床空着。","登山男")
		"Route227House_ExpertF":shelter(g,"婆婆")
		"Route217WestHouse_Hiker":
			if g._flags().get("s_pick_VisibleItems_Route217_HM08",false):
				side.receive(g,"s_icicle_plate","ICICLE_PLATE",1,"登山男")
			else:FR.say(g,"风雪太大，我把攀岩的秘传学习器掉在屋子附近了。","登山男")
		"CommonScript_ShardCostWindowRoute212":board(g,side,"ROUTE_212")
		"CommonScript_ShardCostWindowSnowpointCity":board(g,side,"SNOWPOINT_CITY")
		"CommonScript_ShardCostWindowSurvivalArea":board(g,side,"SURVIVAL_AREA")
		"Route208House_Book":
			FR.say(g,"摘了树果，记得在松软的土壤里留下一颗。按时浇水，等下一季开花。","树果笔记")
		"Route208House_OldMan":
			var day:=Time.get_date_string_from_system()
			if g._flags().get("s_berry_visit","")==day:
				FR.say(g,"今天的树果已经送给你了。明天再来吧。","树果爷爷")
			else:
				var kinds:=["ORAN_BERRY","ASPEAR_BERRY","RAWST_BERRY","PECHA_BERRY","CHERI_BERRY"]
				var berry:String=kinds[g.rng.randi_range(0,kinds.size()-1)]
				side.give(g,berry)
				side.change(g,"s_berry_visit",day)
				FR.say(g,"刚摘下来的%s，拿去给伙伴尝尝吧。"%side.item_name(berry),"树果爷爷")
		"PokemonCenter2FCommon_AttendantSignTrainerCard":
			FR.say(g,"我来帮你核对记录吧。神奥徽章 %d 枚，神奥图鉴里见过 %d 种宝可梦。"%[badges(g._flags()),side.regional_seen(g)],"训练家卡片柜台")
		"PokemonCenter2FCommon_AttendantUnionRoom":
			FR.say(g,"今天的交流室没有开放。要整理队伍的话，左边的电脑可以直接连到你的寄存箱。","交流室接待员")
		"PokemonCenter2FCommon_AttendantColosseum":
			FR.say(g,"对战室今天休息。想找人切磋的话，去一楼看看吧。有些训练家会结伴旅行，每天在不同的城镇歇脚。","对战室接待员")
		"PokemonCenterB1FCommon_AttendantWifiPlaza":
			FR.say(g,"广场的灯还没亮呢。要在这里等朋友吗？鱼缸旁边有座位。","广场接待员")
		"PokemonCenterB1FCommon_AttendantWiFiClub":
			FR.say(g,"通讯线路还没有接通。别担心，右手边的寄存电脑可以照常用。","俱乐部接待员")
		"PokemonCenterB1FCommon_AttendantInfo":
			FR.say(g,"从右边的扶梯上去就到一楼。要查训练家卡片，再搭一楼左侧的扶梯到二楼。","问讯处")
		"Route209LostTower5F_OldWoman1","Route209LostTower5F_OldWoman2":
			var first_woman:=script.ends_with("1")
			if not g._flags().get("s_defog_lost_tower",false):
				FR.say(g,"雾太浓了。先请宝可梦用清除浓雾驱散它。","老妇人")
			else:side.receive(g,"s_gift_"+script,"SPELL_TAG" if first_woman else "CLEANSE_TAG",1,"老妇人")
		"RuinManiacCaveShort_RuinManiac","RuinManiacCaveLong_RuinManiac","ManiacTunnel_RuinManiac":
			FR.say(g,"我挖掘洞穴，你去寻找不同模样的未知图腾。你已经见过 %d 种了！"%unown_seen(g.save_data).size(),"遗迹迷")
		"SolaceonTownPokemonNewsPress_GymGuide":news(g,side)
		"SolaceonTownEastHouse_NinjaBoy":trader(g,side)
		"SunyshoreCity_SignboardBlank":
			FR.say(g,"沿海边向东，上楼梯后向西去道馆，向南去灯塔。\n从这里往北穿过桥底，就到沙滩了。","滨海市步行图")
		"SunyshoreCity_SignboardVistaLighthouse":
			FR.say(g,"滨海灯塔　乘电梯可到瞭望台。\n返回市区请沿西边的太阳能栈道走。","瞭望台")
		"SunyshoreCity_SignboardPokemonRock":
			FR.say(g,"从这里往北看！海风一层层磨掉了岩石，留下两只尖尖的耳朵。","海上奇岩")
		"SunyshoreMarket_SealShop":seals_shop(g,side)
		"SunyshoreMarket_EffortRibbonWoman":
			if mon.is_empty():return true
			var effort:=0
			for value in mon.get("effort",{}).values():effort+=int(value)
			if effort>=510:ribbon(g,mon,"努力奖章","努力奖章评定员")
			else:FR.say(g,"再多带%s一起锻炼吧。"%mon.name,"努力奖章评定员")
		"FootstepHouse_DrFootstep":
			if mon.is_empty():return true
			if int(mon.get("friendship",0))>=255:ribbon(g,mon,"足迹奖章","足迹博士")
			else:FR.say(g,"从%s的足迹能读出它对你的信赖。多陪它旅行吧。"%mon.name,"足迹博士")
		"SunyshoreCityEastHouse_Julia":
			if mon.is_empty():return true
			var now:=Time.get_date_string_from_system()
			if g._flags().get("s_julia_day","")==now:FR.say(g,"今天聊得很开心。我们明天再聊吧。","文子")
			else:g._pick("要陪文子聊聊今天的心情吗？",["坐下来聊聊","稍后再来"],func(i):
				if i==0:
					g._flags().s_julia_day=now
					ribbon(g,mon,DAY_RIBBONS[int(Time.get_date_dict_from_system().weekday)],"文子")
					g._persist())
		"ResortAreaRibbonSyndicate1F_CashierF":ribbon_shop(g)
		"PoketchCo1F_PoketchCoPresident":
			var n:=badges(g._flags())
			var apps: Array=g.save_data.get_or_add("s_apps",[])
			for reward in [[1,"备忘录"],[3,"标记地图"],[5,"通信搜寻"],[7,"招式相性"]]:
				if n>=int(reward[0]) and not apps.has(reward[1]):
					apps.append(reward[1])
					g._persist()
					FR.say(g,"已把%s安装到你的宝可表上了。"%reward[1],"宝可表公司社长")
					return true
			FR.say(g,"拿到更多神奥徽章，再来领取新的应用吧。","宝可表公司社长")
		_:return false
	return true
