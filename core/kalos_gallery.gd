extends RefCounted
## The report, testimony and restoration happen on different visits.
static func damaged(flags: Dictionary) -> bool:
	return flags.get("ks_museum_case",false) and not flags.get("ks_suit2",false)

static func plaque(flags: Dictionary,o: Dictionary) -> String:
	if int(o.gallery_id)==0 and damaged(flags):
		return "《日落后七分钟》　洋红色的油漆从天空一路淌到塔下，盖住了最先亮灯的那户人家。"
	return str(o.text)

static func tour(flags: Dictionary) -> Array:
	var opening:="进门往前走，日落中的棱镜塔就是《日落后七分钟》。试着找找看，哪一扇窗最先亮了灯？"
	if damaged(flags):
		opening="中央的画受损了，馆长正在调查。先看看西侧的帆船和东侧的林荫小路吧。"
	elif flags.get("ks_suit2",false):
		opening="中央的《日落后七分钟》已经修复。塔下第一扇亮起的窗子又能看清了。"
	return [opening,"东西两翼的楼梯都通向二楼。看完远山，往北上三楼，最后从另一边走回来。画下的铜牌写着每幅画的故事。"]

static func paint(view: Node2D,tile: Array) -> void:
	var offset:=Vector2(tile[0]*16+8,tile[1]*16-10)
	var stroke:=[Vector2(-23,-9),Vector2(15,9),Vector2(-6,4),Vector2(19,-10),Vector2(10,7)]
	for i in range(1,stroke.size()):
		var a:Vector2=offset+stroke[i-1]
		var b:Vector2=offset+stroke[i]
		view.draw_line(a+Vector2.DOWN,b+Vector2.DOWN,Color("582d53"),4)
		view.draw_line(a,b,Color("e14570"),3)
	for p in [Vector2(-7,3),Vector2(16,8),Vector2(3,-1),Vector2(-18,-3)]:
		view.draw_rect(Rect2(offset+p,Vector2(2,6)),Color("d43267"))
