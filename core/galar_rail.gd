extends RefCounted
## Each stop needs a story visit on that same save. Registering for the
## league, a badge from elsewhere or a rail pass alone does not open a line.
const STOPS := {
	"galar_wedgehurst_station_room":["木杆镇","g_train"],
	"galar_meetup_station_room":["旷野地带","g_train"],
	"galar_motostoke_station_room":["机擎市","g_leon_card"],
	"galar_hammerlocke_station_room":["拳关市","g_hammer_rose"],
	"galar_wyndon_station_room":["宫门市","g_wyndon_arrival"]}

static func stops(here:String,flags:Dictionary)->Array:
	var result:=[]
	if not STOPS.has(here) or not flags.get("g_train",false):return result
	var chapter=load("res://core/galar_campaign.gd")
	for id in STOPS:
		if id==here or not flags.get(STOPS[id][1],false):continue
		if chapter.gate({"region":"galar","map":id},flags).is_empty():
			result.append(id)
	return result

static func board(g)->void:
	var f:Dictionary=g._flags()
	var here:String=g.world.map_data.id
	var names:=stops(here,f).map(func(id):return STOPS[id][0])
	var msg:="下一班列车正在检票。先和左边候车厅的赫普碰面吧。"
	if names:msg="本站开往"+"、".join(names)+"的列车可以上车。到访其他城镇并完成当地会面后，会有新的班次。"
	if here=="galar_wyndon_station_room":
		if f.get("g_staff_3",false):msg+="\n右侧有单轨列车检票机，使用钥匙可以前往"+("对战塔。" if f.get("g_champion",false) else "洛兹大厦。")
	elif here=="galar_wedgehurst_station_room" and f.get("dlc_pass",false):msg+="\n铠岛和王冠雪原的旅客，请找左侧的列车员。"
	g._dialog([msg],STOPS[here][0]+"站")

static func tickets(g)->void:
	var here:String=g.world.map_data.id
	var options:=stops(here,g._flags())
	if not options:
		board(g)
		return
	var labels:=options.map(func(id):return "开往"+STOPS[id][0])
	labels.append("留在本站")
	g._pick(STOPS[here][0]+"站　选择列车",labels,func(i):
		if i<0 or i>=options.size() or g.world.map_data.id!=here:return
		var id:String=options[i]
		if id not in stops(here,g._flags()):return
		var room:Dictionary=g.get_node("/root/Data").load_map("galar",id)
		g._do_warp({"region":"galar","map":id,"at":room.get("platform",room.spawn),"facing":"down"}))

static func monorail(g)->void:
	if not g._flags().get("g_staff_3",false) or not g._bag_count("单轨列车钥匙"):
		g._dialog(["通往大厦的单轨列车停在另一侧。需要单轨列车钥匙才能打开闸门。"],"单轨列车")
		return
	load("res://core/galar_later.gd").use(g,"单轨列车钥匙")
