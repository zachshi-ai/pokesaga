extends Control
## A platform sign opens this route selector. Only the middle of a
## completed journey changes the map. No simulation steps or encounters
## are generated while walking across the boarding plate.
const UI:=preload("res://core/field_ui.gd")
const ROOT:="res://assets/street_layers/architecture/wetland_"
const STOPS:=["sinnoh_great_marsh_1","sinnoh_great_marsh_2","sinnoh_great_marsh_3",
	"sinnoh_great_marsh_4","sinnoh_marsh","sinnoh_great_marsh_6"]
const COMPANY:=Color("#1b4946")
const ROW_COLOURS:=[Color("#4b8771"),Color("#c26946"),Color("#557599")]
const JOURNEY:=2.62
var game
var sites:=[]
var origin:int
var target:=0
var elapsed:=0.
var transferred:=false
var car:Sprite2D
var actor_path:=PackedVector2Array()
var curtain:ColorRect
var page:Control
var finished:=false

static func open(g)->void:
	var platform:Dictionary=g.world.map_data.hoenn_art.get("wetland_stop",{})
	if platform.is_empty() or not g.save_data.has("s_marsh"):
		g._dialog(["请先在南门购票。游猎期间可以自由乘车。"],"大湿地快车")
		return
	var panel:=new()
	panel.name="WetlandLine"
	g.menu_layer.add_child(panel)
	g.panel_open+=1
	g._guard_warp_input()
	g._set_hud_visible(false)
	panel.setup(g,int(platform.platform))

func setup(g,stop:int)->void:
	game=g
	origin=stop
	set_process(false)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for mid in STOPS:
		sites.append(Data.load_map("sinnoh",mid).hoenn_art.wetland_stop)
	page=UI.sheet(self)
	show_route()
	curtain=UI.sheet(self,COMPANY)
	curtain.modulate.a=0.
	curtain.hide()

func rect(box:Control,x:int,y:int,w:int,h:int,c:Color)->void:
	var strip:=ColorRect.new()
	strip.color=c
	strip.mouse_filter=MOUSE_FILTER_IGNORE
	UI.place(box,strip,x,y,w,h)

func line(box:Control,text:String,x:int,y:int,w:int,h:int,fs:int,c:Color,center:=false)->void:
	var l:=UI.label(text,fs,c)
	if center:l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(box,l,x,y,w,h)

func show_route()->void:
	var ticket:Dictionary=game.save_data.s_marsh
	var sightings:Dictionary=game.save_data.get("s_marsh_daily",{})
	var today:bool=sightings.get("day","")==Time.get_date_string_from_system()
	rect(page,0,0,480,51,COMPANY)
	rect(page,0,50,480,3,UI.SUN)
	UI.place(page,UI.art(ROOT+"tram0.png"),13,5,29,40)
	line(page,"大湿地快车",52,7,132,34,19,UI.CARD)
	line(page,"原野球 %d　余 %d 步"%[ticket.balls,ticket.steps],190,8,185,34,14,Color("#ffe7a3"),true)
	var back:=UI.button("返回",handle_back)
	back.name="Back"
	UI.place(page,back,396,8,73,34)
	line(page,"西岸",13,54,204,23,12,UI.MUTED,true)
	line(page,"东岸",263,54,204,23,12,UI.MUTED,true)
	rect(page,237,80,6,200,COMPANY)
	rect(page,239,80,2,200,UI.SUN)
	for i in 3:
		var top:=77+i*70
		rect(page,209,top+29,60,4,ROW_COLOURS[i])
		var hub:=Panel.new()
		hub.add_theme_stylebox_override("panel",UI.box(UI.CARD,ROW_COLOURS[i],10))
		UI.place(page,hub,229,top+20,22,22)
		line(page,["北","中","南"][i],227,top+18,26,26,13,ROW_COLOURS[i],true)
		for side in 2:
			var n:=i*2+side+1
			var here:=origin==n
			var col:=13+250*side
			var button:=UI.button("",select.bind(n),here)
			button.name="Stop%d"%n
			button.tooltip_text="第%d区　%s"%[n,sites[n-1].name]
			UI.place(page,button,col,top,204,62)
			var photo:=UI.art(ROOT+"view%d.png"%n)
			photo.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
			UI.place(button,photo,5,4,75,54)
			line(button,"%d区　%s"%[n,sites[n-1].name],87,5,114,26,14,UI.CARD if here else UI.INK)
			var note:="本站" if here else ("出口" if n==6 else "前往")
			if today and sightings.get("seen",{}).has(str(n)) and sightings.has(str(n)):
				var species:String=Data.species_of(int(sightings[str(n)])).name
				note=("本站 · " if here else "发现 ") + species
			line(button,note,87,31,115,23,12,UI.SUN if here else ROW_COLOURS[i])
	line(page,"选区乘车，沿途不计步。南门在第 6 区。",16,286,448,29,13,UI.MUTED,true)

func select(n:int)->void:
	if target or finished:return
	if n==origin:finish();return
	if not game.save_data.has("s_marsh") or game.world.map_data.id!=STOPS[origin-1]:
		finish()
		return
	target=n
	page.hide()
	curtain.show()
	var w=game.world
	car=Sprite2D.new()
	car.name="ReserveTram"
	car.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	car.z_index=999
	w.add_child(car)
	# From the sides or behind the kiosk, walk around its solid foot.
	var stand:=platform(origin)
	var approach:Vector2=w.player_pos
	actor_path.append(approach)
	if approach.y<stand.y-1.:
		approach.x=stand.x+(-1 if origin%2 else 1)
		actor_path.append(approach)
	if approach.y!=stand.y:
		approach.y=stand.y
		actor_path.append(approach)
	if approach!=stand:actor_path.append(stand)
	actor_path.append(rail(origin))
	set_process(true)
	_process(0.)

func platform(n:int)->Vector2:
	var xy:Array=sites[n-1].counter
	return Vector2(xy[0],xy[1]+1)

func rail(n:int)->Vector2:
	return Vector2(33.5 if n%2 else 1.5,platform(n).y)

func midpoint()->void:
	if transferred:return
	transferred=true
	var dest:=platform(target)
	var w=game.world
	w._player_sprite.show()
	w._player_shadow.show()
	game._do_warp({"region":"sinnoh","map":STOPS[target-1],"at":[int(dest.x),int(dest.y)],
		"platinum_native":true,"wetland_tram":true})
	if w.map_data.id!=STOPS[target-1]:
		finish()
		return
	w.facing="down"
	w.finish_walk()
	game._persist()

func along(path:PackedVector2Array,f:float)->Vector2:
	var left:=0.
	for i in range(1,path.size()):left+=path[i-1].distance_to(path[i])
	left*=clampf(f,0.,1.)
	for i in range(1,path.size()):
		var gap:=path[i-1].distance_to(path[i])
		if left<=gap and gap>0.:
			game.world.facing="down" if path[i].y!=path[i-1].y else ("right" if path[i].x>path[i-1].x else "left")
			return path[i-1].lerp(path[i],left/gap)
		left-=gap
	return path[-1]

func _process(delta:float)->void:
	if finished or target==0:return
	elapsed+=delta
	var half:=JOURNEY*.5
	if elapsed>=half:midpoint()
	if finished:return
	if elapsed>=JOURNEY:finish();return
	var w=game.world
	var n:=target if transferred else origin
	var direction:=1 if target>origin else -1
	var t:=elapsed-half if transferred else elapsed
	# Glide to a stop, keep the coach stationary while crossing the
	# gangway, then accelerate. The curtain covers the map exchange.
	var travel:float=pow(1.-clampf(t/.48,0.,1.),2)
	var depart:float=pow(clampf((t-.85)/.46,0.,1.),2)
	var cross:=clampf((t-.45)/.43,0.,1.)
	var visible_hero:=cross>.18 if transferred else cross<.82
	var path:=PackedVector2Array([rail(n),platform(n)]) if transferred else actor_path
	var place:=along(path,cross)
	var station:=rail(n)
	car.texture=load(ROOT+"tram%d.png"%(int(elapsed*11)%4))
	# The buffers at the two termini stop the car. A train reverses
	# out of those platforms instead of crossing the exit footpath.
	var approach:= -1 if n<=2 else (1 if n>=5 else direction)
	var onward:=1 if n<=2 else (-1 if n>=5 else direction)
	car.position=(station*16+Vector2(8,-4+(onward*depart-approach*travel)*153)).round()
	curtain.modulate.a=1.-smoothstep(0.,.18,absf(elapsed-half))
	w.render_pos=place
	w.frame_col=1+int(elapsed*12)%2 if 0.<cross and cross<1. else 0
	w._sync_player()
	w._player_sprite.visible=visible_hero
	w._player_shadow.visible=visible_hero

func handle_back()->void:
	# During a ride, B skips the rest of the animation, not the transfer.
	if target:midpoint()
	finish()

func finish()->void:
	if finished:return
	finished=true
	set_process(false)
	if is_instance_valid(car):
		car.hide()
		car.queue_free()
	var w=game.world
	w.render_pos=Vector2(w.player_pos)
	w.frame_col=0
	w._player_sprite.show()
	w._sync_player()
	game._guard_warp_input()
	game.panel_open=maxi(0,game.panel_open-1)
	game._set_hud_visible(game.panel_open==0)
	hide()
	queue_free()
