extends Control
signal closed
signal trip_requested(region_id: String)

const UI := preload("res://core/field_ui.gd")
const Chart := preload("res://scenes/atlas_chart.gd")
const NAVY := Color("#224e4d")
const TEAL := Color("#347c64")
const PAPER := Color("#f4f2e5")
const KIND := {"city":"城市","town":"城镇","route":"道路","landmark":"地标","crossing":"通道","facility":"设施"}

var regions: Dictionary
var graph: Dictionary
var here_region := ""
var here_map := ""
var here_tile := Vector2.ZERO
var here_name := ""
var travel := false
var viewing_art := false
var region_id := ""
var place_id := ""
var chart
var scroll: ScrollContainer
var travel_flags := {}
var restrictions := {}
var obstruction := ""
var street_notice: Control
var route: Array[String] = []

func setup(catalog: Dictionary, map_data: Dictionary, for_travel: bool, tile := Vector2i.ZERO, location_name := "", flags: Dictionary = {}) -> void:
	travel_flags = flags
	regions = catalog
	graph = Data.load_json("res://content/world_graph.json")
	here_region = str(map_data.get("region",""))
	here_map = str(map_data.get("id",""))
	here_name = location_name if location_name != "" else str(map_data.get("name",""))
	here_tile = Vector2(tile)
	travel = for_travel
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_render()

func _btn(text: String, action: Callable, active := false) -> Button:
	var b := UI.button(text,action,active)
	b.custom_minimum_size = Vector2(0,30)
	b.add_theme_font_size_override("font_size",12)
	if active:
		b.add_theme_stylebox_override("normal",UI.box(TEAL,TEAL,5))
	return b

func _current_place() -> String:
	if region_id != here_region:
		return ""
	var parent: String = regions[region_id].get("indoor",{}).get(here_map,"")
	if not parent.is_empty():return parent
	var nearest := INF
	var found := ""
	for p in regions[region_id].locations:
		if p.map == here_map:
			var dist := here_tile.distance_squared_to(Vector2(p.at[0],p.at[1]))
			if dist < nearest:
				found = p.id
				nearest = dist
	return found

func _title(p: Dictionary) -> String:
	if p.id=="galar_rose" and travel_flags.get("g_champion",false):return "对战塔"
	return str(p.name)

# Read the directed, in-game openings. Selection never changes story flags
# and does not turn the selected destination into an instant travel target.
func _check_access(region: Dictionary) -> void:
	restrictions.clear()
	if not region.has("approaches"):return
	var campaign=load("res://core/galar_campaign.gd")
	for id in region.approaches:
		var message: String=""
		if region_id=="galar":
			var target: Dictionary=load("res://core/galar_tower.gd").switch_map("galar_wyndon",{"region":"galar","map":id},travel_flags)
			message=campaign.gate(target,travel_flags)
		if message.is_empty() and id in region.sea and not travel_flags.get("g_water_bike",false):
			message="需要能在水上行驶的洛托姆自行车。到伽勒尔９号道路完成升级后，骑车沿浮标下水。"
		if not message.is_empty():restrictions[id]=message

func _directions(region: Dictionary, source: String, goal: String, planned := false) -> Array[String]:
	var result: Array[String] = []
	if not region.has("approaches") or goal.is_empty() or not region.approaches.has(source):
		return result
	var queue := [source]
	var previous := {source:""}
	var cursor := 0
	while cursor<queue.size() and not previous.has(goal):
		var current: String=queue[cursor]
		cursor+=1
		for destination in region.approaches[current]:
			if previous.has(destination) or (not planned and restrictions.has(destination)):continue
			previous[destination]=current
			queue.append(destination)
	if not previous.has(goal):
		if not planned:return _directions(region,source,goal,true)
		return result
	var point:=goal
	while not point.is_empty():
		result.push_front(point)
		point=previous[point]
	return result

func _close_notice() -> void:
	if is_instance_valid(street_notice):
		street_notice.queue_free()
		street_notice=null

func _why_closed() -> void:
	if is_instance_valid(street_notice):return
	street_notice=Control.new()
	UI.place(self,street_notice,0,0,480,320)
	UI.sheet(street_notice,Color("#142e38a0"))
	var card:=Panel.new()
	card.add_theme_stylebox_override("panel",UI.box(PAPER,TEAL,9))
	UI.place(street_notice,card,58,70,364,180)
	UI.place(card,UI.label("前方路段尚未开放",16,NAVY),18,10,325,25)
	var hint:=UI.label(obstruction,14,NAVY)
	hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	UI.place(card,hint,18,38,328,82)
	UI.place(card,_btn("返回地图",_close_notice,true),116,129,132,38)

func _guide(region: Dictionary,points: Dictionary,current: String) -> void:
	var source: String=route[0]
	var destination: String=route[-1]
	var note := ""
	for i in range(1,route.size()):
		if restrictions.has(route[i]):
			obstruction=str(points[route[i]].name)+"　"+str(restrictions[route[i]])
			chart.closed_from=i
			var locked:=_btn("未通行 · "+str(points[route[i]].name)+"  ›",_why_closed)
			locked.clip_text=true
			locked.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			locked.add_theme_color_override("font_color",Color("#90482f"))
			UI.place(self,locked,88,275,224,38)
			return
	if route.size()==1:
		note="你在这里" if current==destination else "领航员所在的街区"
		if region.indoor.has(here_map) and current==destination:note="走出建筑，回到街区"
	else:
		var turn: String=region.approaches[source][route[1]]
		if current.is_empty():
			note="从"+str(points[source].name)+"出发"
		elif region.indoor.has(here_map):
			note="先离开建筑"
		else:
			note=turn+" → "+str(points[route[1]].name)
		var wet: bool=route.any(func(k):return k in region.sea)
		if wet:note+="  ·  需水上自行车"
	var caption: String=points[destination].name
	if route.size()>1:caption+="  ·  "+str(route.size()-1)+" 段"
	for row in [[caption,273,13,NAVY],[note,293,11,TEAL]]:
		var info:=UI.label(row[0],row[2],row[3])
		info.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(self,info,90,row[1],223,20)

func _render(preserve_scroll := 0) -> void:
	route.clear()
	obstruction=""
	UI.clear(self)
	UI.sheet(self,PAPER)
	var world_view := region_id.is_empty()
	var region: Dictionary = regions.get(region_id,{})
	if viewing_art:
		_render_hoenn_art()
		return
	var band := ColorRect.new()
	band.color = NAVY
	UI.place(self,band,0,0,480,42)
	UI.place(band,_btn("‹ 返回",handle_back),6,5,52,32)
	var title := "地区领航" if travel else "世界全景地图"
	UI.place(band,UI.label(title if world_view else str(region.name),18,Color.WHITE),68,2,153,36)
	var location := UI.label("当前位置　"+here_name,11,Color("#bce8e8"))
	location.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	location.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(band,location,210,5,260,30)
	chart = Chart.new()
	UI.place(self,chart,6,49,308,217)
	var points := {}
	var edges := []
	var current := ""
	if world_view:
		var plate: Array = graph.plate.size
		for id in graph.regions:
			var entry: Dictionary = graph.regions[id]
			points[id] = {"name":entry.name,"pos":Vector2(entry.at[0]/float(plate[0]),entry.at[1]/float(plate[1]))}
		var insets: Dictionary = Data.load_json("res://content/atlas_insets.json")
		for extra in graph.specials:
			if insets.has(extra.id):
				var xy: Array = insets[extra.id]
				points[extra.id] = {"name":extra.name, "minor":true, "layer":extra.kind=="layer","pos":Vector2(xy[0],xy[1])*.01}
		for passage in Data.world_passages:
			edges.append([passage.a,passage.b])
		current = here_region
		chart.setup("world",points,edges,current,"")
		chart.picked.connect(_select_region)
	else:
		for p in region.locations:
			points[p.id] = {"name":_title(p),"town":p.kind in ["town","city"],"water":p.id in region.get("sea",[]),"pos":Vector2(p.pos[0],p.pos[1])*.01}
		current = _current_place()
		_check_access(region)
		route=_directions(region,current if not current.is_empty() else str(region.hub.map),place_id)
		chart.setup(region_id,points,region.connections,current,place_id)
		chart.itinerary=route.duplicate()
		chart.picked.connect(func(id): _select_place(id,true))
	var list_title := "地区索引" if world_view else "地点索引"
	UI.place(self,UI.label(list_title,14,NAVY),323,46,151,24)
	scroll = UI.scroll(self,Vector2(320,73),Vector2(155,193))
	var list := UI.list_box(scroll,3)
	if world_view:
		for id in graph.regions:
			if regions.has(id):
				_row(list,regions[id].name,_select_region.bind(id),id==here_region)
		for special in graph.specials:
			if regions.has(special.id):
				_row(list,special.name,_select_region.bind(special.id),special.id==here_region)
	else:
		for p in region.locations:
			_row(list,_title(p),_select_place.bind(str(p.id)),p.id==place_id)
	scroll.set_deferred("scroll_vertical",preserve_scroll)
	UI.place(self,_btn("−",func(): chart.magnify(-.5)),6,277,36,34)
	UI.place(self,_btn("＋",func(): chart.magnify(.5)),45,277,36,34)
	if world_view:
		UI.place(self,UI.label("选择地区，查看道路与城镇",12,NAVY),91,277,235,34)
	elif not route.is_empty():
		_guide(region,points,current)
	else:
		var txt := str(region.name)
		for p in region.locations:
			if p.id == place_id:
				txt = "%s · %s" % [p.name,KIND.get(p.kind,"地点")]
				break
		var info := UI.label(txt,12,NAVY)
		info.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(self,info,91,277,128 if region_id=="hoenn" else 213,34)
		if region_id=="hoenn":
			UI.place(self,_btn("丰缘地图",_show_hoenn_art),222,276,88,36)
	if travel and not world_view:
		UI.place(self,_btn("出发前往"+str(region.name),_depart,true),314,274,161,40)
	else:
		var button := _btn("定位当前地区",_locate)
		button.disabled = not regions.has(here_region)
		UI.place(self,button,320,275,154,38)

func _show_hoenn_art() -> void:
	viewing_art = true
	_render()

func _render_hoenn_art() -> void:
	var band := ColorRect.new()
	band.color = NAVY
	UI.place(self,band,0,0,480,42)
	UI.place(band,_btn("‹ 返回",handle_back),6,5,52,32)
	UI.place(band,UI.label("丰缘地区地图",18,Color.WHITE),68,2,177,36)
	UI.place(band,UI.label("宝可导航 · 绿宝石",11,Color("#bce8e8")),271,5,202,30)
	var sea := ColorRect.new()
	sea.color = NAVY
	UI.place(self,sea,0,42,480,278)
	chart = Chart.new()
	UI.place(self,chart,46,57,388,238)
	chart.setup("hoenn_map",{},[],"","")
	UI.place(self,_btn("−",func(): chart.magnify(-.5)),4,275,38,36)
	UI.place(self,_btn("＋",func(): chart.magnify(.5)),438,275,38,36)

func _row(list: VBoxContainer, text: String, action: Callable, active: bool) -> void:
	var b := _btn(text,action,active)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.clip_text=true
	b.custom_minimum_size.y = 34
	list.add_child(b)

func _select_region(id: String) -> void:
	if not regions.has(id):
		return
	region_id = id
	place_id = _current_place()
	if place_id.is_empty():
		var hub: Dictionary = regions[id].hub
		for p in regions[id].locations:
			if str(p.map)==str(hub.map) and p.at==hub.at:
				place_id = str(p.id)
				break
	_render()
	if not route.is_empty():_scroll_to_selected()

func _scroll_to_selected() -> void:
	for i in regions[region_id].locations.size():
		if regions[region_id].locations[i].id==place_id:
			scroll.set_deferred("scroll_vertical",maxi(0,i*37-74))
			return

func _select_place(id: String,from_map := false) -> void:
	var keep_zoom: float = chart.zoom
	var keep_pan: Vector2 = chart.pan
	var keep_scroll := scroll.scroll_vertical
	place_id = id
	_render(keep_scroll)
	chart.zoom = keep_zoom
	chart.pan = keep_pan
	if from_map:_scroll_to_selected()
	elif chart.zoom>1.0:chart.reveal(id)
	chart.queue_redraw()

func _locate() -> void:
	_select_region(here_region)
	var current := _current_place()
	if not current.is_empty():
		_select_place(current)

func _depart() -> void:
	if is_queued_for_deletion() or not travel or not regions.has(region_id):
		return
	var destination := region_id
	_finish()
	trip_requested.emit(destination)

func _finish() -> void:
	if is_queued_for_deletion():
		return
	hide()
	queue_free()
	closed.emit()

func handle_back() -> void:
	if is_instance_valid(street_notice):
		_close_notice()
	elif viewing_art:
		viewing_art = false
		_render()
	elif region_id != "":
		region_id = ""
		place_id = ""
		_render()
	else:
		_finish()
