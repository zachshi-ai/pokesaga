extends "res://scenes/field_visit.gd"
## Mining only changes rewards and greeting counters in the surface
## save. No underground cell can become a regional transfer point.
const SITE := "sinnoh_underground"
const ART := preload("res://core/sinnoh_mining.gd")
var state:Dictionary
var area:Dictionary
var worker:Vector2i
var spent:Dictionary
var lights
var guide:Control
var counter:Label
var face_site:=Vector2i(-1,-1)
var survey:Dictionary
var returning:=false

class Glints extends Node2D:
	var ore:Array
	var spent:Dictionary
	var player
	var age:=0.0
	var blink:=-1
	func _process(delta:float):
		age+=delta
		var frame:=int(age*6)
		if frame!=blink:
			blink=frame
			queue_redraw()
	func _draw():
		for cell in ore:
			var spot:=Vector2i(cell[0],cell[1])
			if player!=null and player.player_pos.distance_squared_to(spot)>240:continue
			var p:=Vector2(spot*16+Vector2i(8,8))
			if spent.has("%d_%d"%[spot.x,spot.y]):
				for i in [-4,0,3]:draw_circle(p+Vector2(i,i%3),2.0,Color("#272032"))
				continue
			var sun:=Color("#ffe999")
			var white:=Color("#fffdd7")
			draw_circle(p,12,Color("#ffd47326"))
			draw_circle(p,7,Color("#ffad3846"))
			for i in [-4,0,4]:
				var a:=p+Vector2(i,-1 if i==0 else 2)
				draw_circle(a,3.0,Color("#a3533b"))
				draw_rect(Rect2(a-Vector2(2,2),Vector2(4,4)),Color("#ffc147"))
				draw_line(a-Vector2(1,1),a+Vector2(1,-2),white)
			var q:=p+Vector2(0,-3)
			var ray:=Vector2(0,4+abs(4-blink%8))
			draw_line(q-ray,q+ray,white,2)
			draw_line(q-ray.orthogonal()*.7,q+ray.orthogonal()*.7,sun,2)


class Diagram extends Control:
	var view
	var tex:Texture2D
	var bounds:=Rect2(42,57,396,197)
	func _draw():
		var fit:float=minf(bounds.size.x/tex.get_width(),bounds.size.y/tex.get_height())
		var box:=Rect2(bounds.get_center()-tex.get_size()*fit/2,tex.get_size()*fit)
		draw_rect(Rect2(0,0,480,320),Color("#0c1821ef"))
		draw_texture_rect(tex,box,false,Color("#86a5af"))
		var start:=Vector2(view.area.origin[0],view.area.origin[1])
		for cell in view.area.sites:
			var key:="%d_%d"%[int(cell[0]),int(cell[1])]
			if not view.spent.has(key):
				var pt:=box.position+(Vector2(cell[0]+0.5,cell[1]+0.5)-start)*fit
				draw_circle(pt,3.2,Color("#492d22"))
				draw_circle(pt,2.2,Color("#ffdc54"))
		var here:=box.position+(Vector2(view.field.player_pos)+Vector2(.5,.5)-start)*fit
		draw_circle(here,6,Color("#183240"))
		draw_circle(here,4,Color("#72ffdf"))
		draw_arc(here,8,0,TAU,16,Color("#aaffde"),1.6)


static func district(mid:String) -> int:
	var number:=mid.trim_prefix("sinnoh_").trim_prefix("route_").get_slice("_",0).to_int()
	var key:=mid.trim_prefix("sinnoh_")
	if number in [216,217] or key.begins_with("acuity") or key in ["snowpoint","celestic","canalave","iron_island"]:return 0
	if number in [214,215] or number>=224 or key in ["fight","survival","resort","veilstone","stark","battle_frontier","spring","spring_path"]:return 1
	if number in [209,210] or key in ["hearthome","solaceon","trophy_garden"]:return 3
	if number in [212,213,222,223] or key in ["pastoria","sunyshore","valor_lakefront","valor","lake_valor_drained","league"]:return 5
	if number in [201,202,203,218,219,220,221] or key in ["twinleaf","sandgem","jubilife","verity_lakefront","verity","lake_verity_low_water","pal_park"]:return 4
	return 2

static func guide_actor(district_data:Dictionary) -> Dictionary:
	return {"at":district_data.guide,"platinum_gfx":"OBJ_EVENT_GFX_HIKER","facing":"right","name":"探险者"}

func begin(g,zone:=-1) -> void:
	if zone<0:zone=district(g.world.map_data.id)
	var map:Dictionary=g.get_node("/root/Data").load_map("sinnoh",SITE).duplicate()
	area=map.excavation_zones[zone]
	state=g.save_data.get_or_add(SITE,{"greeted":false})
	spent=state.get_or_add("areas",{}).get_or_add(str(zone),{})
	map.spawn=area.spawn
	worker=Vector2i(area.guide[0],area.guide[1])
	open(g,area.name+"　地图", "回地面")
	name="UndergroundWalk"
	title.pressed.connect(toggle_chart)
	on_step=refresh
	on_back=surface
	on_action=inspect
	counter=caption(Rect2(166,9,147,30),13,GOLD)
	for cell in area.sites:
		survey[Vector2i(cell[0],cell[1])]="%d_%d"%[int(cell[0]),int(cell[1])]
	enter(map,[guide_actor(area)])
	lights=Glints.new()
	lights.spent=spent
	lights.player=field
	lights.ore=area.sites
	lights.z_index=5
	field.add_child(lights)
	message("金光是矿点。点它走过去，贴着岩壁按 A 开挖。",4.5)
	build_chart()

func build_chart() -> void:
	guide=Diagram.new()
	guide.view=self
	guide.tex=load(area.diagram)
	add_child(guide)
	guide.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	guide.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	guide.hide()
	var h:=caption(Rect2(12,10,342,31),16,MINT)
	h.text=area.name+"　地下通道"
	h.reparent(guide)
	var legend:=caption(Rect2(10,269,452,32),14,GOLD)
	legend.text="绿色圆点是你　·　金点是可调查的岩壁"
	legend.reparent(guide)
	var done:=chip("返回",Rect2(384,8,84,38))
	done.reparent(guide)
	done.pressed.connect(toggle_chart)
	guide.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed:toggle_chart())

func toggle_chart() -> void:
	if ended:return
	if frozen and not guide.visible:return
	guide.visible=not guide.visible
	if guide.visible:guide.queue_redraw()
	suspend(guide.visible)

func handle_back() -> void:
	if is_instance_valid(guide) and guide.visible:
		toggle_chart()
		return
	super.handle_back()

func surface() -> void:
	if returning:return
	returning=true
	game.save_data.erase(SITE)
	close()
	game._persist()

func refresh() -> void:
	var p:Vector2i=field.player_pos
	face_site=Vector2i(-1,-1)
	counter.text="可挖  %d 处"%[area.sites.size()-spent.size()]
	if p.distance_squared_to(worker)==1:
		prompt.text="A　和探险者打招呼"
		return
	if spent.size()>=area.sites.size():
		prompt.text="这片的矿点已经挖完了"
		return
	# Trace the nearest usable approach along the passages. A straight
	# line to the nearest glint can point straight at a wall.
	var todo:=[p]
	var paths:={p:Vector2i.ZERO}
	var lengths:={p:0}
	var cursor:=0
	while cursor<todo.size() and cursor<1400:
		var tile:Vector2i=todo[cursor]
		cursor+=1
		for key in DIRS:
			var n:Vector2i=tile+DIRS[key]
			if paths.has(n):continue
			if survey.has(n) and not spent.has(survey[n]):
				if tile==p:
					face_site=n
					prompt.text="A　调查发光的岩壁"
				else:
					var arrows:={"left":"←","right":"→","up":"↑","down":"↓"}
					prompt.text="最近矿点　%s  %d 步"%[arrows[DIRS.find_key(paths[tile])],lengths[tile]]
				return
			if n==worker or field.blocked_by_terrain(n):continue
			todo.append(n)
			paths[n]=DIRS[key] if tile==p else paths[tile]
			lengths[n]=lengths[tile]+1
	prompt.text="查看地图，寻找金色矿点"

func inspect() -> void:
	if field.player_pos.distance_squared_to(worker)==1:
		if ART.greet(game,state):
			message("探险者打了招呼！沿着金光找矿脉吧。")
		else:message("刚刚见过啦。下次来会有新伙伴。")
	elif face_site.x>=0:
		var key:="%d_%d"%[face_site.x,face_site.y]
		if spent.has(key):return
		suspend(true)
		ART.dig(game,func(started:bool):
			if ended:return
			if started:spent[key]=true
			suspend(false)
			refresh()
			game._persist()
			if started:message("岩层已经松动，去找下一处金光吧。",2.0))
	else:
		message("点左上角查看矿区。矿点要靠近后调查。")
