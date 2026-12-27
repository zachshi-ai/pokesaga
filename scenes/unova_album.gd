extends "res://scenes/field_visit.gd"
## Standalone conversations assembled from archived event casts.
## Always read B2 data explicitly so browsing from BW does not change eras.
const SETS:=[[597,598,599,600,601,603,606,607],[526,527,528,529,530,563,564]]
const TITLES:=["两年前的片段","白 2 的另一面"]
var group:=0
var page:=0
var caption_bar:Label
var target:Dictionary

static func sheet(g,n:int) -> Dictionary:
	return g.get_node("/root/Data").load_unova_map("unova_b2_zone_"+str(n),"b2")

static func album(g,which:int) -> void:
	if not g._flags().get("u2_champion",false) or which<0 or which>=SETS.size():return
	var labels:=[]
	for n in SETS[which]:labels.append(sheet(g,n).facility_room.title)
	labels.append("合上相册")
	g._pick(TITLES[which],labels,func(i):
		if i<SETS[which].size():new().view(g,which,i))

func view(g,which:int,start:int) -> void:
	group=which
	open(g,"下一页","回目录")
	name="UnovaAlbum"
	caption_bar=caption(Rect2(159,9,225,32),14,IVORY_COLOR)
	title.pressed.connect(next_page)
	on_back=finish
	on_action=talk
	on_step=nearby
	turn(start)

const IVORY_COLOR:=Color("#fff6c8")

func finish() -> void:
	close()
	album(game,group)

func next_page() -> void:
	if ready_for_input():turn((page+1)%SETS[group].size())

func turn(i:int) -> void:
	page=i
	var data:=sheet(game,SETS[group][i])
	var card:Dictionary=data.facility_room
	title.text="%d / %d   下一页"%[i+1,SETS[group].size()]
	caption_bar.text=card.title
	enter(data,card.cast)
	var zoom:float=field.cam.zoom.y
	var bounds:Array=data.hoenn_art.camera_bounds
	field.cam.limit_top=mini(field.cam.limit_top,int(bounds[1])-ceili(45.0/zoom))
	field.cam.limit_bottom=maxi(field.cam.limit_bottom,int(bounds[3])+ceili(17.0/zoom))
	field.cam.force_update_scroll()
	note.text=""

func nearby() -> void:
	target={}
	for dir in [field._dir_vec(),Vector2i.UP,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.DOWN]:
		var guest:Dictionary=field._npc_at(field.player_pos+dir)
		if not guest.is_empty():
			target=guest
			break
	prompt.text="点人物走近交谈" if target.is_empty() else "A　"+str(target.name)

func talk() -> void:
	if target.is_empty():
		message("点人物或走到身边，再按 A 交谈。")
		return
	var dlg=game._dialog(target.lines,target.name)
	suspend(true)
	dlg.closed.connect(func():suspend(false),CONNECT_ONE_SHOT)
