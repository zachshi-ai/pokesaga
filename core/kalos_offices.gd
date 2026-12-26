extends RefCounted
## Guests on the avenues use actual trainer IDs, party abilities and bag
## entries. Nothing is placed on the walkable side of the counter.
const GIFTS={
	"claw":[["先制之爪",1,"held"]],
	"timing":[["先机球",3,"ball"],["计时球",3,"ball"]],
	"veil":[["星星碎片",1,"other"]],
	"scale":[["美丽鳞片",1,"evo"]],
	"protein":[["攻击增强剂",1,"heal"]],
	"belt":[["达人带",1,"held"]]
}
const PRIZES=[[],["哞哞鲜奶","heal"],["PP 提升剂","medicine"],["PP极限提升剂","medicine"],["神奇糖果","medicine"],["大师球","ball"]]

static func veil(g)->bool:
	for mon in g.save_data.party:
		if not mon is Dictionary or mon.get("is_egg",false) or int(mon.get("species_id",0))<=0:continue
		var ab: int=int(mon.get("ability",0))
		var name: String=g.get_node("/root/Data").abilities.get(ab,{}).get("name",mon.get("ability_name",""))
		if name in ["芳香幕","花幕","甜幕"]:return true
	return false

static func talk(g,row:Dictionary)->void:
	var duty:String=row.lumiose_job
	if duty=="prints":
		escort(g)
		return
	if duty=="numbers":
		check_number(g)
		return
	if duty=="triste":
		if int(g.save_data.get("kalos_style",0))<90:
			g._dialog(row.lines,row.name)
		else:
			g._heal_party()
			g._dialog(["给常客的热茶和点心。你的伙伴们也精神多了。"],row.name)
		return
	var key="ks_office_"+duty
	if not GIFTS.has(duty) or g._flags().get(key,false) or (duty=="veil" and not veil(g)):
		g._dialog(row.lines,row.name)
		return
	var lines: Array=row.lines.duplicate()
	if duty=="veil":lines=["谢谢你让我观察这种特性！给你一块闪闪发亮的星星碎片。"]
	for gift in GIFTS[duty]:
		g._give_item(gift[0],gift[1],gift[2])
		lines.append("收到了%s%s。"%[gift[0]," × %d"%gift[1] if gift[1]>1 else ""])
	g._flags()[key]=true
	g._persist()
	g._dialog(lines,row.name)

static func check_number(g)->void:
	var today:=Time.get_date_string_from_system()
	var state:Dictionary=g.save_data.get_or_add("kalos_loto",{})
	if str(state.get("date",""))<today:
		state.assign({"date":today,"number":g.rng.randi_range(0,65535)})
		g._persist()
	if state.get("paid",false):
		g._dialog(["今天的号码是 %05d。奖品已经领过了，明天再来吧。"%int(state.number)],"抽奖员")
		return
	g._pick("一起看看队伍和电脑箱里的训练家编号？",["核对号码","离开"],func(i):
		if i!=0 or state.get("paid",false):return
		var owner:=preload("res://core/crystal_wild_events.gd").trainer(g)
		var win:=preload("res://core/sinnoh_dailies.gd").best_match(g.save_data,int(state.number),owner)
		var digits:=int(win.digits)
		var lines:=["今天的幸运号码是 %05d。"%int(state.number)]
		if digits>0:
			var gift:Array=PRIZES[digits]
			g._give_item(gift[0],1,gift[1])
			state.paid=true
			lines.append("%s里的%s对上了末 %d 位！收下这份%s吧。"%[win.place,win.mon,digits,gift[0]])
		else:lines.append("有点可惜。如果今天和别人交换了伙伴，可以再来试一次。")
		g._persist()
		g._dialog(lines,"抽奖员"))

static func stairwell(g)->void:
	if g._flags().get("ks_empty_office",false) or g.world.player_pos!=Vector2i(18,7):return
	# Several rooms can be crossed before the render queue frees the old
	# tile layers. Look only in the current map's active render nodes.
	var layer:Node
	for field in g.world._tile_nodes:
		layer=field.get_node_or_null("ExitSigns")
		if layer!=null:break
	if layer==null:return
	var shade:=Sprite2D.new()
	shade.name="HallVisitor"
	shade.z_index=24
	shade.position=Vector2(15*16+8,7*16)
	preload("res://core/field_neighbours.gd").face(shade,"HEX_MANIAC","right")
	layer.add_child(shade)
	shade.modulate=Color(0.8,0.74,1.0,0.68)
	var arrival:=shade.create_tween()
	arrival.tween_property(shade,"position:x",16*16+8,0.38)
	g._flags().ks_empty_office=true
	g._persist()
	var dialog=g._dialog(["楼梯上又传来半声脚步。\n「……我等的那个人，还没回来。」"],"走廊里的女孩")
	dialog.closed.connect(depart.bind(weakref(shade),arrival),CONNECT_ONE_SHOT)

static func depart(actor:WeakRef,arrival:Tween)->void:
	var shade:Sprite2D=actor.get_ref()
	if shade==null or not shade.is_inside_tree():return
	arrival.kill()
	preload("res://core/field_neighbours.gd").face(shade,"HEX_MANIAC","left")
	var fade=shade.create_tween()
	fade.tween_property(shade,"position:x",12*16,0.54)
	fade.parallel().tween_property(shade,"modulate:a",0.,0.54)
	fade.tween_callback(shade.queue_free)


static func escort(g)->void:
	var stops:Array=g.world.map_data.get("hoenn_art",{}).get("photo_gallery",[])
	if stops.size()!=5:return
	var mid:String=g.world.map_data.id
	var names:=["入口接待台","林间小路","春汛","雪水","东侧茶室"]
	var nearest:=0
	for index in range(1,stops.size()):
		if absi(int(stops[index][0])-g.world.player_pos.x)<absi(int(stops[nearest][0])-g.world.player_pos.x):
			nearest=index
	var choices:Array=[0,1,2,3,4]
	choices.erase(nearest)
	var labels:=choices.map(func(n):return names[n])
	labels.append("自己逛")
	g._pick("想先看哪一段？",labels,func(i):
		if i<0 or i>=choices.size() or g.world.map_data.id!=mid:return
		g.held_dir=""
		g.run_held=false
		g._do_warp({"region":"kalos","map":mid,"at":stops[choices[i]],"kalos_native":true,"facing":"up"}))
