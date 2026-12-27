extends Control
signal closed
signal trip_requested(region_id: String)

const UI := preload("res://core/field_ui.gd")
const Access := preload("res://core/atlas_access.gd")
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
var chapters := {}
var grotto_entrance := ""
var gates := {}
var checked: Dictionary = {}
var query := ""
var overview_query := ""
var overview_scroll := 0
var overview_zoom := 1.0
var overview_pan := Vector2.ZERO
var filter: LineEdit
var rows: VBoxContainer
var row_index := []
var room_hit := ""
var first_stop := ""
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
	var parent: String = Access.owner(regions[region_id],here_map,travel_flags,grotto_entrance)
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
	gates={}
	if not region.has("approaches"):return
	if region.has("steps"):
		var edition:=region_id+str(region.hub.map)
		if not checked.has(edition):
			checked[edition]=Access.restrictions_for(region_id,region,travel_flags)
		gates=checked[edition]
		return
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
			if previous.has(destination):continue
			if not planned and (restrictions.has(destination) or gates.get(current,{}).has(destination)):continue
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
	street_notice.set_meta("menu_sheet",true)
	UI.place(self,street_notice,0,0,480,320)
	UI.sheet(street_notice,Color("#142e38a0"))
	var card:=Panel.new()
	card.add_theme_stylebox_override("panel",UI.box(PAPER,TEAL,9))
	UI.place(street_notice,card,27,12,426,296)
	var region:Dictionary=regions[region_id]
	var points:Dictionary=chart.points
	var title:=UI.label("路线　"+str(points[route[-1]].name),16,NAVY)
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(card,title,15,5,187,36)
	var back:=_btn("返回地图",_close_notice,true)
	UI.place(card,back,304,6,111,34)
	var journey:=UI.scroll(card,Vector2(12,46),Vector2(402,239))
	var detail:=UI.list_box(journey,5)
	var earlier:=_btn("↑",func():journey.scroll_vertical-=198)
	var later:=_btn("↓",func():journey.scroll_vertical+=198)
	earlier.accessibility_name="路线向上翻页"
	later.accessibility_name="路线向下翻页"
	UI.place(card,earlier,210,6,41,34)
	UI.place(card,later,256,6,41,34)
	var bar:=journey.get_v_scroll_bar()
	var limits:=func():
		if not is_instance_valid(earlier) or not is_instance_valid(bar):return
		earlier.disabled=bar.value<=0
		later.disabled=bar.value+bar.page>=bar.max_value-1
		earlier.visible=bar.max_value>bar.page
		later.visible=earlier.visible
	bar.changed.connect(limits)
	bar.value_changed.connect(func(_v):limits.call())
	limits.call_deferred()
	if not obstruction.is_empty():
		detail.add_child(UI.wrapped("未通行 · "+obstruction,14,Color("#9b4733")))
	if room_hit!="":
		detail.add_child(UI.wrapped("要找的地点　"+room_hit,14,NAVY))
	var current:=_current_place()
	if current!="" and region.indoor.has(here_map):
		detail.add_child(UI.wrapped("从"+here_name+"返回"+str(points[current].name),13,TEAL))
	elif current=="" and travel:
		detail.add_child(UI.wrapped("转移器 · "+Access.landing(region_id,region,travel_flags,chapters),13,TEAL))
	detail.add_child(UI.wrapped("起点　"+str(points[route[0]].name),14,NAVY))
	for i in range(1,route.size()):
		var a:String=route[i-1]
		var b:String=route[i]
		var mode:String=region.approaches[a][b]
		var ink:=Color("#954736") if chart.closed_from>0 and i>=chart.closed_from else TEAL
		var hops:Array=region.get("steps",{}).get(a,{}).get(b,[])
		if hops.size()>1:
			var pass_list:=PackedStringArray()
			for j in hops.size()-1:
				var place:String=region.titles[hops[j].map]
				pass_list.append(str(hops[j].via)+" → "+place)
			detail.add_child(UI.wrapped("\n".join(pass_list),12,UI.MUTED))
			mode=str(hops[-1].via)
		detail.add_child(UI.wrapped("%02d　%s → %s"%[i,mode,points[b].name],14,ink))
	detail.add_child(UI.wrapped("路线按出入口规划。沿途还可能需要道具、招式或完成当地事件。",12,UI.MUTED))
	back.grab_focus()

func _guide(region: Dictionary,points: Dictionary,current: String) -> void:
	var source: String=route[0]
	var destination: String=route[-1]
	var note := ""
	for i in range(1,route.size()):
		var step:Dictionary=gates.get(route[i-1],{}).get(route[i],{})
		if restrictions.has(route[i]) or not step.is_empty():
			first_stop=str(points[route[i]].name)
			if not step.is_empty() and step.map!=route[i]:
				first_stop=region.titles.get(step.map,first_stop)
			obstruction=first_stop+"　"+str(step.get("message",restrictions.get(route[i],"")))
			chart.closed_from=i
			break
	if route.size()==1:
		note="你在这里" if current==destination else "从这里出发"
		if region.indoor.has(here_map) and current==destination:note="当前所在街区"
	else:
		var turn: String=region.approaches[source][route[1]]
		if current.is_empty():
			note="从"+str(points[source].name)+"出发"
		elif region.indoor.has(here_map):
			note="先返回"+str(points[source].name)
		else:
			note=turn+" → "+str(points[route[1]].name)
		if route.any(func(k):return k in region.sea):
			note+="  ·  需水上自行车"
	if room_hit!="" and route.size()==1:note=room_hit
	if not first_stop.is_empty():note="未通行 · "+first_stop
	var caption: String=points[destination].name
	if route.size()>1:caption+="  ·  "+str(route.size()-1)+" 段"
	var hit:=_btn("未通行 · "+first_stop if first_stop!="" else "路线 · "+caption,_why_closed)
	hit.accessibility_name=caption+"，"+note+"，查看路线"
	hit.clip_text=true
	for key in ["font_color","font_focus_color","font_hover_color","font_pressed_color","font_hover_pressed_color"]:
		hit.add_theme_color_override(key,Color.TRANSPARENT)
	UI.place(self,hit,87,272,224,42)
	for row in [[caption,1,13,NAVY],[note,20,11,TEAL if first_stop=="" else Color("#a24533")]]:
		var info:=UI.label(row[0],row[2],row[3])
		info.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(hit,info,7,row[1],197,20)
	UI.place(hit,UI.label("›",19,TEAL),204,0,18,40)

func _render(preserve_scroll := 0) -> void:
	route.clear()
	obstruction=""
	first_stop=""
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
	if not world_view:
		title=region.name
		if region_id=="unova":title+=" · 两年后" if region.hub.map=="unova_aspertia" else " · 两年前"
	UI.place(band,UI.label(title,17,Color.WHITE),68,2,153,36)
	var caption:="当前　"+here_name
	if travel and not world_view:caption=Access.landing(region_id,region,travel_flags,chapters)
	var location := UI.label(caption,12,Color("#ceefdc"))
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
		chart.zoom=overview_zoom
		chart.pan=overview_pan
	else:
		for p in region.locations:
			points[p.id] = {"name":_title(p),"town":p.kind in ["town","city"],"water":p.id in region.get("sea",[]),"pos":Vector2(p.pos[0],p.pos[1])*.01}
		current = _current_place()
		_check_access(region)
		var source:String=current if not current.is_empty() else _start(region)
		route=_directions(region,source,place_id)
		var art_key:=region_id
		if region_id=="unova" and region.hub.map=="unova_aspertia":art_key="unova_b2"
		chart.setup(art_key,points,_roads(region),current,place_id)
		chart.itinerary=route.duplicate()
		chart.picked.connect(func(id): _select_place(id,true))
	filter=UI.search(self,"搜索地区" if world_view else "搜地点、建筑",320,47,155,32)
	filter.text=query
	filter.text_changed.connect(func(value:String):
		query=value
		_show_rows()
		scroll.scroll_vertical=0)
	scroll=UI.scroll(self,Vector2(320,83),Vector2(155,183))
	rows=UI.list_box(scroll,3)
	_show_rows()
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
	if region_id=="":
		overview_scroll=scroll.scroll_vertical
		overview_zoom=chart.zoom
		overview_pan=chart.pan
		overview_query=query
	query=""
	room_hit=""
	region_id = id
	place_id = _current_place()
	if place_id.is_empty():place_id=_start(regions[id])
	_render()
	_scroll_to_selected()

func _scroll_to_selected() -> void:
	var i:=row_index.find(place_id)
	if i>=0:scroll.set_deferred("scroll_vertical",maxi(0,i*37-74))

func _select_place(id: String,from_map := false,room:="" ) -> void:
	var keep_zoom: float = chart.zoom
	var keep_pan: Vector2 = chart.pan
	var keep_scroll := scroll.scroll_vertical
	place_id = id
	room_hit=room
	if from_map and not row_index.has(id):query=""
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
		room_hit=""
		query=overview_query
		_render(overview_scroll)
	else:
		_finish()

func _start(region:Dictionary)->String:
	if region_id=="alola" and not travel_flags.get("a_visited_alola_hauoli",false):
		return "alola_hauoli_outskirts"
	var match_id: String=region.hub.map
	for pin in region.locations:
		if pin.map==region.hub.map:
			match_id=pin.id
			if pin.at==region.hub.at:break
	return match_id

func _roads(region:Dictionary)->Array:
	if not region.has("steps"):return region.connections
	var lines:=[]
	for edge in region.connections:
		var mode:String=region.approaches.get(edge[0],{}).get(edge[1],"")
		if mode in ["西岸乘船","码头乘船","渡轮","高铁","冲浪","客机","8号线","旅馆入梦","梦境","乘船"]:
			continue
		lines.append(edge)
	return lines

func _plain(value:String)->String:
	return value.to_lower().replace(" ","").replace("　","").replace("・","").replace("·","")

func _show_rows()->void:
	UI.clear(rows)
	row_index.clear()
	var needle:=_plain(query)
	if region_id=="":
		var keys:Array=graph.regions.keys()
		for special in graph.specials:keys.append(special.id)
		for id in keys:
			if regions.has(id) and (needle.is_empty() or _plain(regions[id].name).contains(needle)):
				_row(rows,regions[id].name,_select_region.bind(id),id==here_region)
				row_index.append(id)
	else:
		var region:Dictionary=regions[region_id]
		var extra:={}
		if not needle.is_empty():
			for mid in region.get("titles",{}):
				var label:String=region.titles[mid]
				if not _plain(label).contains(needle):continue
				var key:=Access.owner(region,mid,travel_flags,grotto_entrance)
				if key.is_empty():key=mid
				if not extra.has(key) or str(extra[key]).length()>label.length():
					extra[key]=label
		for p in region.locations:
			var title:=_title(p)
			var match_room:=""
			if not needle.is_empty() and not _plain(title).contains(needle) and not str(p.id).to_lower().contains(needle):
				if not extra.has(p.id):continue
				match_room=extra[p.id]
			_row(rows,title if match_room=="" else match_room,_select_place.bind(str(p.id),false,match_room),p.id==place_id)
			row_index.append(p.id)
	if row_index.is_empty():
		rows.add_child(UI.label("  没有匹配的地点",13,NAVY))
		rows.add_child(_btn("清空搜索",func():
			query=""
			filter.text=""
			_show_rows()))
