extends Control
## Pixel map. Markers and route links follow the same coordinates as the generated coastlines.
signal picked(id: String)

var art: Texture2D
var points: Dictionary = {}
var edges: Array = []
var itinerary: Array[String] = []
var closed_from := -1
var label_boxes: Dictionary = {}
var here := ""
var selected := ""
var overview := false
var district :=""
var zoom := 1.0
var pan := Vector2.ZERO
var anchor := Vector2.ZERO
var pan_start := Vector2.ZERO
var pressed := false
var moved := false

func setup(chart_id: String, markers: Dictionary, links: Array, current: String, focus: String) -> void:
	var path := "res://assets/atlas/%s.webp" % chart_id
	if chart_id == "hoenn_map":
		path = "res://assets/emerald/ui/hoenn_map.png"
	art = load(path) if ResourceLoader.exists(path) else null
	points = markers
	edges = links
	here = current
	selected = focus
	overview = chart_id == "world"
	district=chart_id
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	clip_contents = true
	queue_redraw()

func _pos(id: String) -> Vector2:
	return (points[id].pos as Vector2) * size * zoom + pan

func magnify(step: float) -> void:
	var new_zoom := clampf(zoom + step, 1, 3)
	var center := size * .5
	if step>0 and points.has(selected):
		center=_pos(selected).clamp(Vector2.ZERO,size)
	pan = center + (pan-center) * (new_zoom/zoom)
	zoom = new_zoom
	_limit_pan()
	queue_redraw()

func _limit_pan() -> void:
	pan = pan.clamp(size*(1-zoom), Vector2.ZERO)

func reveal(id: String) -> void:
	if not points.has(id):return
	var coord := _pos(id)
	var margin:=Vector2(42,25)
	if not Rect2(margin,size-2*margin).has_point(coord):
		pan += size*.5 - coord
		_limit_pan()
		queue_redraw()

func _relief_labels() -> void:
	var labels: Array = []
	var obstacles: Array[Rect2] = [Rect2(4,4,18,28)]
	var important: Array[Rect2] = []
	var barrier: String = itinerary[closed_from] if closed_from > 0 else ""
	var font:=get_theme_default_font()
	for id in points:
		var coord:=_pos(id)
		var radius := 8 if id in [barrier, here, selected] else (4 if points[id].get("town",false) or overview else 3)
		var marker := Rect2(coord.round()-Vector2.ONE*radius, Vector2.ONE*radius*2)
		obstacles.append(marker)
		if radius == 8: important.append(marker)
		if id==selected:labels.push_front(id)
		elif id==here:labels.insert(1 if labels.has(selected) else 0,id)
		elif points.size()<=12 or points[id].get("town",false) or (zoom>=2.3 and not overview) or (overview and (not points[id].get("minor",false) or zoom>=1.7)) or (zoom>=2.0 and id in itinerary):
			labels.append(id)
	for id in labels:
		var pos:=_pos(id)
		if not Rect2(Vector2.ZERO,size).has_point(pos):continue
		var primary: bool=id==selected or id==here
		var words:=str(points[id].name)
		if not primary and points[id].get("town",false):words=words.get_slice("·",0)
		var fs:=11 if primary or overview or points.size()<22 else 10
		var width:=ceilf(font.get_string_size(words,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x)
		var extent:=Vector2(width+6,fs+5)
		var spots := [Vector2(-extent.x*.5,9),Vector2(-extent.x*.5,-extent.y-9),
			Vector2(9,-extent.y*.5),Vector2(-extent.x-9,-extent.y*.5)]
		# At this scale the first blocked route can be just above the player's home.
		# Try offset captions as well as the four centred positions on narrow phones.
		if primary or points[id].get("town",false) or overview or points.size()<=21:
			for y in [9,-extent.y-9]:
				for x in [-extent.x+6,-6,9,-extent.x-9]:
					spots.append(Vector2(x,y))
		var best:=Rect2()
		var cost:=INF
		for offset in spots:
			var origin: Vector2=pos+offset
			var box:=Rect2(origin.clamp(Vector2(1,1),size-extent-Vector2.ONE).round(),extent)
			var score := 0.0
			for obstacle in important:
				if box.intersects(obstacle): score += 10000.0
			for obstacle in obstacles:
				score += box.intersection(obstacle).get_area()
			if score < cost:
				best=box
				cost=score
				if cost==0.0:break
		if cost>=10000.0 or (cost>1.5 and not primary):continue
		obstacles.append(best.grow(1))
		if primary:important.append(best.grow(1))
		label_boxes[id]=best
		if primary:
			draw_rect(best,Color("#1d414be8"))
			draw_rect(best,Color("#ffdd92" if id==selected else "#fff9de"),false)
		var baseline:=best.position+Vector2(3,fs+1)
		if not primary:draw_string_outline(font,baseline,words,HORIZONTAL_ALIGNMENT_LEFT,-1,fs,3,Color("#235554"))
		draw_string(font,baseline,words,HORIZONTAL_ALIGNMENT_LEFT,-1,fs,Color("#fff8d7"))

func _central(id:String)->bool:
	return id.begins_with("kalos_lumiose") or id in ["kalos_flare_labs","kalos_tower","kalos_sycamore_lab_lobby"]

func _draw() -> void:
	label_boxes.clear()
	var area := Rect2(pan, size*zoom)
	draw_rect(Rect2(Vector2.ZERO,size), Color("#73b5e1"))
	if art:
		draw_texture_rect(art, area, false)
	for edge in edges:
		if edge.size() < 2 or not points.has(str(edge[0])) or not points.has(str(edge[1])):
			continue
		if district=="kalos" and zoom<1.6 and _central(edge[0]) and _central(edge[1]):continue
		var a := _pos(str(edge[0]))
		var b := _pos(str(edge[1]))
		if itinerary.is_empty():
			draw_line(a,b,Color("#645c45"),2.5 if overview else 2.0,false)
			draw_dashed_line(a,b,Color("#ffdf82"),1.0,4,true,false)
		else:
			var sea: bool=points[edge[0]].water or points[edge[1]].water
			if "armor_challenge_beach" in edge and "armor_forest" in edge:
				draw_line(a,b,Color("#92c784"),6,false)
			draw_line(a,b,Color("#306387" if sea else "#615a4b"),3,false)
			if sea:draw_dashed_line(a,b,Color("#bcf7fc"),1.5,3.0,true,false)
			else:draw_line(a,b,Color("#f7eac0"),1.25,false)
	for i in range(1,itinerary.size()):
		var a:=_pos(itinerary[i-1])
		var b:=_pos(itinerary[i])
		if closed_from>=0 and i>=closed_from:
			draw_line(a,b,Color("#87454c"),4,false)
			draw_dashed_line(a,b,Color("#fac19b"),2,3,true,false)
			continue
		draw_line(a,b,Color("#773e34"),5,false)
		draw_line(a,b,Color("#ff9f4a"),3,false)
		var delta:=(b-a).normalized()
		var q:=(a+b)*.5
		if a.distance_to(b)>18:
			for side in [-1,1]:
				draw_line(q+delta*2,q-delta*2+delta.orthogonal()*3*side,Color("#fff3c4"),1.5,false)
	for key in points:
		var pos := _pos(key)
		var minor: bool = points[key].get("minor",false)
		var primary: bool = (overview and (not minor or zoom>=1.9)) or key == selected or key == here
		var town: bool = points[key].get("town",false)
		var r := 4 if primary else (3 if town or overview else 2)
		var marker_rect := Rect2(pos.round()-Vector2(r,r),Vector2(2*r,2*r))
		if key == here:
			draw_rect(marker_rect.grow(3), Color("#fff6bd"),false,1.0)
		draw_rect(marker_rect, Color("#344f57"))
		var marker := Color("#baafd8") if points[key].get("layer",false) else (Color("#9ddad1") if minor else Color("#e6f6ce"))
		draw_rect(marker_rect.grow(-1),Color("#ff8e54") if key==here or key==selected else marker)
		if not itinerary.is_empty():
			if key==selected:draw_rect(marker_rect.grow(2),Color("#fff1b4"),false)
			elif key in itinerary:draw_rect(marker_rect.grow(-1),Color("#ffcb74"))
			continue
	if points.is_empty():
		return
	_relief_labels()
	if not itinerary.is_empty():
		if closed_from>0:
			var pin:=_pos(itinerary[closed_from]).round()
			draw_rect(Rect2(pin-Vector2(5,5),Vector2(11,11)),Color("#9d4548"))
			draw_line(pin+Vector2(-3,0),pin+Vector2(3,0),Color.WHITE,2.0,false)
	# Small north arrow in the map margin.
	draw_colored_polygon(PackedVector2Array([Vector2(12,8),Vector2(8,19),Vector2(12,16),Vector2(16,19)]),Color("#fff7d9"))
	draw_string(get_theme_default_font(),Vector2(9,29),"N",HORIZONTAL_ALIGNMENT_LEFT,-1,9,Color.WHITE)

func _gui_input(event: InputEvent) -> void:
	# Godot synthesizes mouse events from the primary touch on Android.
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if event.pressed:
				magnify(.5 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -.5)
			accept_event()
		elif event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				anchor = event.position
				pan_start = pan
				pressed = true
				moved = false
			elif pressed:
				pressed = false
				if not moved:
					var closest := ""
					var nearest := 14.0
					for id in points:
						var d := _pos(id).distance_to(event.position)
						if d < nearest:
							nearest = d
							closest = id
					if nearest > 7:
						for id in label_boxes:
							if label_boxes[id].has_point(event.position):
								closest = id
								break
					if closest != "":
						picked.emit(closest)
			accept_event()
	elif event is InputEventMouseMotion and pressed:
		var delta: Vector2 = event.position-anchor
		if delta.length()>4:
			moved = true
		if moved:
			pan = pan_start + delta
			_limit_pan()
			queue_redraw()
			accept_event()
