extends RefCounted
## Each address has its own register. Deposits are held outside the
## party, with no level gain. Eggs travel in the same save as the player.
const Party=preload("res://core/party.gd")
const Care=preload("res://core/sinnoh_day_care.gd")
const Traits=preload("res://core/kalos_side_nursery.gd")
const Isles=preload("res://core/alola_field.gd")
const Galar=preload("res://core/galar_moves.gd")
const Desk=preload("res://core/frlg_sidequests.gd")
const PLACES={
	"alola_nursery":"欧哈纳牧场",
	"galar_5_nursery_room":"５号道路",
	"galar_bridge_nursery_room":"桥间空地",
}
const EGG="寄放屋的蛋"
const COST=500

static func save(g)->void:
	if g.world.ranch_layer:g.world.ranch_layer.populate(g.world)
	g._persist()
	g._refresh_hud()

static func open(g)->void:
	var mid:String=g.world.map_data.id
	if not PLACES.has(mid):return
	if not g._flags().get("a_starter" if mid=="alola_nursery" else "g_starter",0):
		g._dialog(["先去领取当地的伙伴，再来办理寄放吧。"],"寄放屋")
		return
	var state:Dictionary=g.save_data.get_or_add("regional_nurseries",{}).get_or_add(mid,{"parents":[],"steps":0})
	var menu:Array=[]
	if state.has("egg"):menu.append("领取宝可梦蛋")
	if state.parents.size()<2:menu.append("寄放伙伴　%d 元"%COST)
	var head:=menu.size()
	for p in state.parents:menu.append("领回%s　Lv.%d"%[p.name,p.level])
	menu.append("查看记录")
	menu.append("离开")
	g._pick(PLACES[mid]+" · 寄放屋",menu,func(i):
		if g.world.map_data.id!=mid:return
		if i>=head and i<head+state.parents.size():
			withdraw(g,state,i-head)
			return
		match str(menu[i]):
			"领取宝可梦蛋":
				if not state.has("egg"):return
				var eggs:Array=g.save_data.get_or_add("nursery_eggs",[])
				if Party.occupied(g.save_data.party)+eggs.size()>=Party.MAX_SIZE:
					g._dialog(["先在队伍里留一个空位吧。蛋会在这里等你。"])
					return
				eggs.append(state.egg)
				state.erase("egg")
				g._give_item(EGG,1,"key")
				save(g)
				g._dialog(["你接过了蛋，带着它出去走走吧。打开背包可以查看孵化进度。"])
			"查看记录":records(g,state)
			"离开":return
			_:offer(g,state,mid)
		)

static func offer(g,state:Dictionary,mid:String)->void:
	if int(g.save_data.money)<COST:
		g._dialog(["每只收取 %d 元。你的钱还不够。"%COST])
		return
	Desk.pick_party(g,"寄放哪一只？等级保持不变。",func(m):
		return not m.get("is_egg",false) and not m.has("fused_part"),func(slot):
		if state.parents.size()>=2 or g.world.map_data.id!=mid:return
		var mon:Dictionary=g.save_data.party[slot]
		var others:bool=g.save_data.party.any(func(m):
			return m is Dictionary and not m.is_empty() and not is_same(m,mon) and not m.get("is_egg",false) and int(m.get("hp",0))>0)
		if not others:
			g._dialog(["至少要留一只还能战斗的伙伴在身边。"])
			return
		if int(g.save_data.money)<COST:return
		g.save_data.money-=COST
		g.save_data.party.remove_at(slot)
		Party.restore_trim(mon,true)
		state.parents.append(mon)
		state.steps=0
		save(g)
		var text:String="收到了 %d 元。我们会好好照顾%s。"%[COST,mon.name]
		if mid=="alola_nursery":text+="去北边的铜铃旁看看它吧。"
		g._dialog([text]))

static func withdraw(g,state:Dictionary,index:int)->void:
	if Party.occupied(g.save_data.party)>=Party.MAX_SIZE:
		g._dialog(["等队伍里有空位了，再来接它吧。"])
		return
	var mon:Dictionary=state.parents[index]
	if not Party.insert_into(g.save_data.party,mon,Party.MAX_SIZE):return
	state.parents.remove_at(index)
	state.steps=0
	save(g)
	g._dialog(["%s 回到了队伍。"%mon.name])

static func records(g,s:Dictionary)->void:
	var notes:Array=["寄放每只 %d 元，领回免费。寄放期间等级不变。"%COST]
	for mid in PLACES:
		var house:Dictionary=g.save_data.get("regional_nurseries",{}).get(mid,{})
		if house.get("parents",[]).is_empty() and not house.has("egg"):continue
		var names:Array=house.parents.map(func(m):return m.name)
		if house.has("egg"):names.append("有蛋待领")
		notes.append("%s　%s"%[PLACES[mid],"、".join(names)])
	if s.parents.size()==2 and not s.has("egg"):
		notes.append("这两只似乎更喜欢各玩各的。" if chance(g,s)==0 else "两只相处得不错。出去走一走，再回来看看吧。")
	g._dialog(notes,"寄放记录")

static func chance(g,s:Dictionary)->int:
	var odds:=Care.compatibility(s.parents[0],s.parents[1],int(g.save_data.get("js_trainer_id",0)))
	if not g._flags().get("ks_oval",false):return odds
	return int({20:40,50:80,70:88}.get(odds,0))

static func local_form(sid:int,alola:bool,seed:Dictionary)->String:
	var key:=str(Data.species_of(sid).get("key",""))
	var form:=key+("_ALOLA" if alola else "_GALAR")
	if seed.get("held","")=="EVERSTONE":
		form=""
		for suffix in ["_ALOLA","_GALAR"]:
			if str(seed.get("form","")).ends_with(suffix):form=key+suffix
	if form=="PIKACHU_ALOLA" or Data.form_of(sid,form).is_empty():return ""
	return form

static func make_egg(g,s:Dictionary,mid:String)->Dictionary:
	var a:Dictionary=s.parents[0]
	var b:Dictionary=s.parents[1]
	var seed:Dictionary=a if int(b.species_id)==132 or a.get("sex","")=="female" else b
	if int(a.species_id)==132:seed=b
	var family:=Care.data()
	var sid:=int(family[str(int(seed.species_id))][1])
	var holds:=[a.get("held",""),b.get("held","")]
	if Care.INCENSE.has(sid) and not holds.has(Care.INCENSE[sid][0]):sid=int(Care.INCENSE[sid][1])
	if sid in [29,32]:sid=[29,32][g.rng.randi_range(0,1)]
	if sid in [313,314]:sid=[313,314][g.rng.randi_range(0,1)]
	if sid==490:sid=489
	var alola:=mid=="alola_nursery"
	var form:=local_form(sid,alola,seed)
	var learn:=Isles.learnset(sid,g._flags(),form) if alola else Galar.learnset(sid,form)
	if learn.is_empty():learn=Data.species_of(sid).get("learnset",[])
	var moves:Array=load("res://core/encounter.gd").moves_for(sid,1,learn).map(func(n):return int(n))
	var allowed:Array=learn.map(func(r):return int(r[1]))
	var inherited:Array=family[str(sid)][3]
	if inherited.is_empty() and Traits.data().has(str(sid)):inherited=Traits.data()[str(sid)][3].map(func(n):return int(n))
	var ma:Array=a.moves.map(func(n):return int(n))
	var mb:Array=b.moves.map(func(n):return int(n))
	for n in ma+mb:
		if n in inherited or n in ma and n in mb and n in allowed:Care.add_move(moves,n)
	if sid==172 and "LIGHT_BALL" in holds:Care.add_move(moves,344)
	var mon:=Party.make(sid,1,moves,form)
	mon.berry=""
	mon.ot_id=int(g.save_data.get("js_trainer_id",0))
	mon.origin=PLACES[mid]+"寄放屋"
	mon.alola_ivs=true
	mon.hyper_trained={}
	Traits.inherit_stats(g,mon,a,b)
	mon.hp_text="%d/%d"%[mon.hp,mon.max_hp]
	return {"mon":mon,"steps":maxi(1,int(family[str(sid)][2]))*256}

static func describe(g)->void:
	var rows:Array=[]
	for egg in g.save_data.get("nursery_eggs",[]):
		rows.append("%s　还需约 %d 步。"%[egg.mon.origin,ceili(float(egg.steps)/stride(g))])
	g._dialog(rows if rows else ["目前没有随身携带的蛋。"],EGG)

static func stride(g)->int:
	var warm:bool=g.save_data.party.any(func(m):return m is Dictionary and m.get("ability",0) in [40,49,"FLAME_BODY","MAGMA_ARMOR"])
	return (2 if warm else 1)*int(load("res://core/alola_side.gd").factor(g,"hatch"))

static func step(g)->void:
	var ledger:Dictionary=g.save_data.get("regional_nurseries",{})
	for mid in ledger:
		var s:Dictionary=ledger[mid]
		if s.parents.size()!=2 or s.has("egg"):continue
		s.steps=int(s.steps)+1
		if int(s.steps)%256==0:
			var odds:=chance(g,s)
			if odds>0 and g.rng.randi_range(0,99)<odds:s.egg=make_egg(g,s,mid)
	var eggs:Array=g.save_data.get("nursery_eggs",[])
	if eggs.is_empty():return
	var pace:=stride(g)
	for egg in eggs:egg.steps=maxi(0,int(egg.steps)-pace)
	# Keep a hatch ready until a normal walking step can present it safely.
	if g.panel_open>0 or not g._dialogs.is_empty() or is_instance_valid(g.active_battle):return
	for egg in eggs:
		if int(egg.steps)>0:continue
		eggs.erase(egg)
		g._consume_item(EGG)
		var result:String=g._store_mon(egg.mon)
		g._record_hatch()
		g._persist()
		var text:String="蛋壳裂开了，%s 孵出来了！"%egg.mon.name
		if result!="party":text+="队伍已满，已送入电脑。"
		g._dialog([text])
		return
