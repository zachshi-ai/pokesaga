extends RefCounted
## Only the bike and best completed lap are saved. A race is local to a
## single visit, so reloading in the last bend never awards a partial lap.
const ITEM := "遥香单车"
const REG := &"kalos_lap"
static var colours: Dictionary

static func allowed(map: Dictionary, flags: Dictionary) -> bool:
	return map.get("kalos_cycling",false) and flags.get("k_bike","") in ["mint","gold"]

static func cancel(world) -> void:
	if world.has_meta(REG): world.remove_meta(REG)

static func talk(g,npc: Dictionary) -> bool:
	if npc.get("kalos_cycles",false):
		if g._flags().has("k_bike"):
			g._dialog(["你的%s车还好骑吗？出门沿街向东走，找赛道起点的计圈员试试吧。" % ("黄色" if g._flags().k_bike=="gold" else "绿色")],npc.name)
		else:
			g._pick("答对就送车！自行车有几只车轮？",["一只","两只","三只"],func(i: int):
				if i!=1:
					g._dialog(["看看展台上那辆车，再数数吧。"],npc.name)
					return
				g._pick("挑一辆喜欢的，选好就定下来了。",["黄色单车","绿色单车"],func(j: int):
					if g._flags().has("k_bike") or j not in [0,1]:return
					g._flags().k_bike="gold" if j==0 else "mint"
					if g._bag_count(ITEM)==0:g._give_item(ITEM,1,"key")
					g._persist()
					g._dialog(["收下了遥香单车！到户外后，从背包里选它就能上车，再用一次就能下来。"],npc.name)))
		return true
	if not npc.get("kalos_circuit",false):return false
	if not g.world.bike:
		g._dialog(["先骑上单车再来报名吧！往西一直走，蓝屋顶的车店就在宝可梦中心旁边。"],npc.name)
		return true
	cancel(g.world)
	var best:=int(g._flags().get("ks_cycle_best",0))
	g._pick("沿深色车道走，向北过黑白线起跑。" + (" 最佳 %d 步"%best if best else ""),["挑战一圈","赛道规则","先不骑"],func(i:int):
		if i==0:
			g.world.set_meta(REG,{"index":0,"steps":0})
			g._dialog(["从右边上赛道，向北过黑白线。顺时针经过三道橙线，再回到起点。"],npc.name)
		elif i==1:g._dialog(["每走一格算一步。顺着箭头骑，走内圈更省步数。下车、驶出车道或离开市区，本圈就作废。"],npc.name))
	return true

static func on_track(map: Dictionary,cell: Vector2i,key:="kalos_track") -> bool:
	for row in map.get(key,[]):
		if int(row[0])!=cell.y:continue
		for i in range(1,row.size(),2):
			if cell.x>=int(row[i]) and cell.x<int(row[i+1]):return true
		break
	return false

static func step(g) -> void:
	var w=g.world
	if not w.has_meta(REG):return
	var lap: Dictionary=w.get_meta(REG)
	var lines: Array=w.map_data.get("kalos_circuit",[])
	var at: Vector2i=w.player_pos
	if not w.bike or lines.is_empty() or (lap.index>0 and not on_track(w.map_data,at)):
		cancel(w)
		g._show_toast("已离开赛道。找计圈员就能再来一圈。")
		return
	if lap.index>0:lap.steps+=1
	var line: Array=lines[lap.index%lines.size()]
	var dir:=Vector2i(line[2],line[3])
	var delta:=at-Vector2i(line[0],line[1])
	if delta.x*dir.x+delta.y*dir.y!=0 or delta.length_squared()>4:return
	if w.last_dir!=dir:
		if w.last_dir==-dir:g._show_toast("逆行了，顺着地上的箭头骑！")
		return
	if lap.index==lines.size():
		var best:=int(g._flags().get("ks_cycle_best",0))
		cancel(w)
		if best==0 or best>lap.steps:
			g._flags().ks_cycle_best=lap.steps
			g._persist()
			g._show_toast("一圈 %d 步，新纪录！"%lap.steps)
		else:g._show_toast("一圈 %d 步，最佳 %d 步。"%[lap.steps,best])
	else:
		g._show_toast("出发！顺着箭头骑。" if not lap.index else "橙线 %d / %d"%[lap.index,lines.size()-1])
		lap.index+=1

static func sheet(flags: Dictionary) -> Texture2D:
	var tint:=str(flags.get("k_bike","mint"))
	if not colours.has(tint):
		var img: Image=preload("res://assets/galar/rotom_bike_land.png").get_image()
		if img.is_compressed():img.decompress()
		# Keep the original rider, tires and highlights. Just paint the frame.
		for y in range(21,img.get_height()):
			for x in img.get_width():
				var c:=img.get_pixel(x,y)
				if c.a>.5 and c.r>c.g*1.4 and c.r>c.b*1.5:
					img.set_pixel(x,y,Color.from_hsv(.122 if tint=="gold" else .39,c.s,c.v,c.a))
		colours[tint]=ImageTexture.create_from_image(img)
	return colours[tint]
