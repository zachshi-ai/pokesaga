extends Node2D
## Fixed field markings for field walkways, script-operated lifts and doorways.
const FONT=preload("res://assets/fonts/field-sans.otf")
var world
var exits: Array=[]
var door_cells:={}
var nearby: Dictionary={}
var last:=Vector2i(-9999,-9999)
var show_label:=true
const Gyms:=preload("res://core/kalos_gyms.gd")
var rink:=false
var spans:=-1
var seams:Array=[]
var mirror_wall:=[]
var work_lights:Array=[]
var league_lights:Array=[]
var won:Dictionary={}
var powered:=false
const Gallery=preload("res://core/kalos_gallery.gd")
var canvas:Array=[]
var damaged:=false
var rail:Array=[]
var rail_offset:=0
var directory:Node2D
var plate:=Rect2()
var facade_widths:={}
var last_view:=Transform2D.IDENTITY
var case_at:Array=[]
var secret:=false
var last_frame:=-1
var last_coords:=Vector2.INF

func setup(field, passages: Array) -> void:
	world=field
	rail=field.map_data.get("hoenn_art",{}).get("sushi_rail",[])
	canvas=field.map_data.get("hoenn_art",{}).get("gallery_canvas",[])
	damaged=not canvas.is_empty() and Gallery.damaged(field.taken)
	case_at=field.map_data.get("hoenn_art",{}).get("secret_shelf",[])
	secret=not case_at.is_empty() and not field.taken.get("k_cafe_password",false)
	league_lights=field.map_data.get("hoenn_art",{}).get("kalos_league_lights",[])
	if league_lights:refresh_league()
	work_lights=field.map_data.get("hoenn_art",{}).get("work_lights",[])
	if work_lights:powered=bool(field.taken.get("k_plant",false))
	seams=field.map_data.get("hoenn_art",{}).get("mirror_faces",[])
	rink=field.map_data.id=="kalos_gym_shalour"
	if rink:spans=Gyms.bridge_spans(world.taken)
	z_index=1001 if field.map_data.get("alola_native",false) else 91
	for row in field.map_data.get("kalos_facades",[]):
		door_cells[Vector2i(row[0],row[1])]=true
	for p in passages:
		if p.has("kalos_label") or p.has("alola_label") or p.has("front_tag"):exits.append(p)
		if p.has("front_tag"):door_cells[Vector2i(p.at[0],p.at[1])]=true
	if not exits.is_empty():
		# Ground arrows, stairs, water and puzzle decals stay beneath people.
		# A doorway name must be above even the tallest façade and tree.
		directory=Node2D.new()
		directory.name="Directory"
		var signage:=CanvasLayer.new()
		signage.layer=1
		add_child(signage)
		signage.add_child(directory)
		directory.draw.connect(draw_caption)
	queue_redraw()

func refresh_league()->void:
	var prefix:="k_again_" if world.taken.get("k_parade",false) else "k_elite_"
	for light in league_lights:
		var lit:bool=world.taken.get(prefix+light[0],false)
		if lit!=won.get(light[0],null):
			won[light[0]]=lit
			if directory:directory.queue_redraw()
			queue_redraw()

func draw_league()->void:
	for n in league_lights.size():
		var light:Array=league_lights[n]
		var lit:bool=won.get(light[0],false)
		# One lantern per wing and one jewel over the central arch.
		for pos in [Vector2(light[1]*16+8,light[2]*16-44),Vector2(198+12*n,367)]:
			var color:=Color(light[3])
			draw_circle(pos,6.,Color("392d48"))
			draw_circle(pos,5.,Color("ffda95"))
			draw_circle(pos,4.,color if lit else Color("574959"))
			if lit:
				draw_circle(pos,2.,Color("fffced"))
				for side in [Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT]:
					draw_line(pos+side*4,pos+side*9,color,2.)

func _process(_dt:float) -> void:
	if world==null:return
	if league_lights:refresh_league()
	if rail and world.get_parent().get("panel_open")==0:
		var shift:=int(Time.get_ticks_msec()/60)
		if shift!=rail_offset:
			rail_offset=shift
			queue_redraw()
	if canvas and damaged!=Gallery.damaged(world.taken):
		damaged=not damaged
		queue_redraw()
	var next_label: bool=world.is_visible_in_tree() and world.get_parent().get("panel_open")==0
	if not case_at.is_empty() and secret==bool(world.taken.get("k_cafe_password",false)):
		secret=not secret
		queue_redraw()
	if work_lights and powered!=bool(world.taken.get("k_plant",false)):
		powered=not powered
		queue_redraw()
	if next_label!=show_label:
		show_label=next_label
		if directory:directory.queue_redraw()
		queue_redraw()
	if rink:
		var now:=Gyms.bridge_spans(world.taken)
		if spans!=now:
			spans=now
			queue_redraw()
	if not seams.is_empty() and is_instance_valid(world._player_sprite):
		var body:Sprite2D=world._player_sprite
		var now:int=body.frame+100*int(body.flip_h)
		if now!=last_frame or last_coords!=body.position:
			last_frame=now
			last_coords=body.position
			var curtain:=mirror_wall
			mirror_wall=[]
			for face in seams:
				if body.position.x<16*face[0]+9 or body.position.x>16*face[2]+7:continue
				if body.position.y<16*face[1]-4 or body.position.y>16*face[1]+40:continue
				mirror_wall=face
				break
			if not mirror_wall.is_empty() or not curtain.is_empty():queue_redraw()
	if directory and not nearby.is_empty() and show_label and last_view!=get_global_transform_with_canvas():
		last_view=get_global_transform_with_canvas()
		directory.queue_redraw()
	if world.player_pos==last:return
	last=world.player_pos
	nearby={}
	if directory:directory.queue_redraw()
	var best:=3.51
	for p in exits:
		var d:float=Vector2(last).distance_to(Vector2(p.at[0],p.at[1]))
		if d<best:
			best=d
			nearby=p
	queue_redraw()

func draw_bridge()->void:
	# Each lowered span leaves a striped pit. The status lights on the
	# rails are visible from the entrance, including when the next gap isn't.
	for i in range(4-spans):
		var pos:=Vector2(288,432+i*64)
		draw_rect(Rect2(pos,Vector2(48,64)),Color("#1b3040"))
		for j in 6:
			for k in 5:
				draw_line(pos+Vector2(k*9+1,j*10+4),pos+Vector2(k*9+4,j*10+7),Color("#2e4760"),2)
		for side in [0,43]:
			draw_rect(Rect2(pos+Vector2(side,0),Vector2(5,64)),Color("#385169"))
			for j in 4:
				draw_rect(Rect2(pos+Vector2(side+1,j*16+4),Vector2(3,3)),Color("#899ba9"))
		if i==3-spans:
			for j in 8:
				draw_rect(Rect2(pos+Vector2(j*6,58),Vector2(6,6)),Color("#edbc66" if j%2 else "#4e5059"))
	for side in [279,345]:
		for i in 4:
			var pos:=Vector2(side,687-13*i)
			draw_rect(Rect2(pos-Vector2(5,6),Vector2(10,13)),Color("#1a344b"))
			draw_circle(pos,4,Color("#4cdec1" if i<spans else "#705565"))
			draw_circle(pos-Vector2(1,1),2,Color("#e7fff8" if i<spans else "#c58d7a"))

func draw_ice() -> void:
	for p in [Vector2i(24,35),Vector2i(18,30),Vector2i(18,13)]:
		if Gyms.ice_gate(p,world.taken):continue
		var span:=Vector2(16,48) if p.x==24 else Vector2(48,16)
		var v:=Vector2(p)*16
		draw_rect(Rect2(v,span),Color("#224968"))
		for i in 3:
			var pos:=v+Vector2(8,8)+(Vector2(0,i*16) if p.x==24 else Vector2(i*16,0))
			draw_line(pos-Vector2(4,2),pos+Vector2(4,2),Color("#76a0bc"),2)
			draw_line(pos+Vector2(4,-2),pos+Vector2(-4,2),Color("#76a0bc"),2)
	for o in world.map_data.objects:
		if o.get("kind","")!="kalos_ice_switch":continue
		var point:=Vector2(o.at[0],o.at[1])*16+Vector2(8,7)
		var rotation_step:=int(world.taken.get("k_ice_turn_"+str(o.color),0))
		var dist:Vector2=[Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT][rotation_step]
		var paint:Color={"pink":Color("#fa7a97"),"blue":Color("#60b0ff"),"green":Color("#8fdf8d"),"yellow":Color("#ffdd62")}[o.color]
		draw_circle(point,10,Color("#254158"))
		draw_circle(point,8,paint)
		draw_line(point-dist*5,point+dist*5,Color("#26394b"),3)
		for side in [-1,1]:
			draw_line(point+dist*5,point+dist.orthogonal()*4*side,Color("#26394b"),2)

func draw_reflection()->void:
	var body:Sprite2D=world._player_sprite
	if not body.visible or body.hframes!=9:return
	# This is a vertical face. Head and feet keep their orientation,
	# while a north-facing pose is seen from the front in the glass.
	var pose:int=[1,0,2,5,6,3,4,7,8][body.frame]
	var frame_size:=Vector2(body.texture.get_width()/9.,body.texture.get_height())
	var distance:=clampf((body.position.y-16*mirror_wall[1])/40.,0,1)
	var size:Vector2=(frame_size*lerpf(.81,.59,distance)).round()
	var center:=Vector2(body.position.x,mirror_wall[1]*16-22-roundf(7*distance))
	var rect:=Rect2((center-size*.5).round(),size)
	if body.flip_h:
		rect.position.x+=rect.size.x
		rect.size.x*=-1
	draw_texture_rect_region(body.texture,rect,Rect2(pose*frame_size.x,0,frame_size.x,frame_size.y),Color(.75,.94,1.,.69-distance*.32))

func _draw() -> void:
	if rail:draw_plates()
	if damaged:Gallery.paint(self,canvas)
	if league_lights:draw_league()
	if work_lights:
		for light in work_lights:
			var pt:=Vector2(light[0],light[1])*16+Vector2(8,light[2] if light.size()>2 else 11)
			draw_rect(Rect2(pt-Vector2(9,2),Vector2(18,5)),Color("352f48"))
			for n in 3:
				var tint:=Color("6ef6bd") if powered else (Color("ff9b67") if n==0 else Color("897683"))
				draw_rect(Rect2(pt+Vector2(6*n-7,-1),Vector2(4,3)),tint)
	if secret:
		var a:=Vector2(case_at[0],case_at[1])*16
		draw_rect(Rect2(a+Vector2(-1,-19),Vector2(18,35)),Color("473442"))
		draw_rect(Rect2(a+Vector2(0,-17),Vector2(16,31)),Color("855048"))
		for y in [-15,-5,5]:
			for x in range(1,14,3):
				var col:Color=[Color("b85243"),Color("6791ac"),Color("c5944a")][posmod(x/3+y,3)]
				draw_rect(Rect2(a+Vector2(x,y),Vector2(2,7)),col)
				draw_rect(Rect2(a+Vector2(x,y+1),Vector2(2,1)),Color("f5dc8e"))
			draw_rect(Rect2(a+Vector2(0,y+7),Vector2(16,2)),Color("d9a66c"))
	if not mirror_wall.is_empty():draw_reflection()
	if rink:draw_bridge()
	if world!=null and world.map_data.get("id","")=="kalos_gym_snowbelle":draw_ice()
	for p in exits:
		var at:=Vector2(p.at[0],p.at[1])*16
		if maxf(absf(p.at[0]-last.x),absf(p.at[1]-last.y))>24:continue
		var style:=str(p.get("source_warp",""))
		if p.has("alola_label") or p.has("front_tag") or world.map_data.has("footpaths"):continue # Markers are baked into the Emerald field image.
		if style.begins_with("script_"):
			draw_rect(Rect2(at+Vector2(2,7),Vector2(12,7)),Color("#39494f"))
			for i in 3:draw_line(at+Vector2(3,8+i*2),at+Vector2(12,8+i*2),Color("#f1d893"))
		else:
			draw_rect(Rect2(at+Vector2(3,10),Vector2(10,4)),Color("#445357"))
			draw_line(at+Vector2(4,11),at+Vector2(11,11),Color("#d8c795"))

func clear_label(rect:Rect2,screen:Rect2,tx:Transform2D)->bool:
	if not screen.grow(-3).encloses(rect):return false
	var w:=screen.size.x
	var h:=screen.size.y
	# Allow for the mobile controls, location name and START button.
	for pad in [Rect2(0,h-145,145,145),Rect2(w-153,h-139,153,139),Rect2(w-85,0,85,53),Rect2(0,0,149,40)]:
		if rect.intersects(pad):return false
	var head:=Vector2(world.render_pos)*16.
	var scale:=tx.get_scale()
	if rect.intersects(Rect2(tx*(head-Vector2(3,18)),Vector2(22,36)*scale)):return false
	for row in world.npcs:
		var xy:=Vector2(row.at[0],row.at[1])
		if Vector2(last).distance_squared_to(xy)>180.:continue
		if rect.intersects(Rect2(tx*(xy*16-Vector2(1,16)),Vector2(18,32)*scale)):return false
	return true

func half_front(pos:Vector2i)->float:
	# Match the real anchor, even on asymmetric facades or raised mats.
	# Cache each frontage only after approaching it, never load a whole town.
	if not facade_widths.has(pos):
		var half:=22.
		var art:Dictionary=world.map_data.hoenn_art
		for row in art.p+art.get("street_props",[]):
			if int(row[1])!=pos.x or int(row[2]) not in [pos.y,pos.y-1]:continue
			if row.size()<4 or not str(row[0]).begins_with("res://"):continue
			var tex:Texture2D=load(row[0])
			half=maxf(half,maxf(row[3][0],tex.get_width()-row[3][0]))
		facade_widths[pos]=half
	return facade_widths[pos]

func draw_caption()->void:
	plate=Rect2()
	if nearby.is_empty() or not show_label:return
	var label:String=nearby.get("alola_label",nearby.get("kalos_label",nearby.get("front_tag","")))
	if nearby.has("front_tag") and nearby.has("alola_label") and label.count("・")==1 and label.length()>8:
		label=label.get_slice("・",1)
	if world.map_data.id=="galar_wyndon" and nearby.get("to",{}).get("map","")=="galar_rose" and world.taken.get("g_champion",false):
		label="对战塔"
	if won.get(nearby.get("kalos_victory",""),false):label+=" · 已胜"
	var width:float=ceilf(FONT.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+18
	# The south sill lies directly under the player after every arrival.
	# Keep the destination on the far side of the doorway, clear of the
	# head, the lower touch buttons, and the printed direction chevron.
	var dy:=int(nearby.at[1])-last.y
	var transform_now:=get_global_transform_with_canvas()
	var marker:Vector2=transform_now*(Vector2(nearby.at[0],nearby.at[1])*16+Vector2(8,0))
	var view:Rect2=directory.get_viewport_rect()
	var lift:float=17.*transform_now.y.y+4 if dy>0 else (-27. if dy<0 else -18.*transform_now.y.y-25.)
	var pos:=(marker+Vector2(-width/2,lift)).round()
	var side:=0
	if door_cells.has(Vector2i(nearby.at[0],nearby.at[1])):
		# Put the name beside the lintel. A badge reader, sliding door,
		# steps and any guest at the door stay in full view.
		var zoom:=transform_now.y.y
		var span:=half_front(Vector2i(nearby.at[0],nearby.at[1]))
		var sill:=marker.y+(16*zoom if nearby.get("trigger","")=="door" else 0.)
		var preferred:=1 if int(nearby.at[0])>=last.x else -1
		# Look for clear space beyond the roofline first. Even for a wide
		# hall, keep the badge, lintel and illuminated centre unobscured.
		for edge in [span+4.,maxf(32.,span*.68),32.,22.]:
			var gap:=ceilf(edge*zoom)
			for up in [23,35,46,12,58,70,82,96,108,122]:
				for signum:int in [preferred,-preferred]:
					var start:=Vector2(marker.x+(gap if signum==1 else -gap-width),sill-up*zoom-11).round()
					if clear_label(Rect2(start,Vector2(width,22)),view,transform_now):
						pos=start
						side=signum
						break
				if side:break
			if side:break
		if not side:
			pos.y=round(sill-44.*zoom-26)
			pos.y=maxf(pos.y,view.position.y+3)
			dy=-1
	pos.x=clampf(pos.x,ceilf(view.position.x+3),floorf(view.end.x-width-3))
	if pos.y<view.position.y+2 or pos.y+22>view.end.y-2:return
	plate=Rect2(pos,Vector2(width,22))
	var ink:=Color("223241")
	var rim:=Color("dfc288")
	var paper:=Color("fff9d9")
	directory.draw_rect(Rect2(pos+Vector2(1,2),Vector2(width,21)),Color("1c242869"))
	directory.draw_rect(Rect2(pos+Vector2(2,0),Vector2(width-4,22)),ink)
	directory.draw_rect(Rect2(pos+Vector2(0,2),Vector2(width,18)),ink)
	directory.draw_rect(Rect2(pos+Vector2(2,2),Vector2(width-4,18)),rim,false,1.)
	directory.draw_string(FONT,pos+Vector2(9,16),label,HORIZONTAL_ALIGNMENT_LEFT,-1,14,paper)
	if side:
		var tip:=pos+Vector2(0 if side==1 else width-1,11)
		for i in 5:
			directory.draw_rect(Rect2(tip+Vector2(-i*side,-4+i),Vector2(1,9-2*i)),ink)
		directory.draw_rect(Rect2(tip+Vector2(0,-2),Vector2(1,5)),rim)
		directory.draw_rect(Rect2(tip+Vector2(-side,-1),Vector2(1,3)),rim)
		return
	var point:=Vector2(roundf(clampf(marker.x,pos.x+5,pos.x+width-5)),pos.y+(0 if dy>0 else 22))
	for i in 3:
		directory.draw_rect(Rect2(point+Vector2(-3+i,-i-1 if dy>0 else i),Vector2(7-i*2,1)),ink)
	directory.draw_rect(Rect2(point+Vector2(-1,-1 if dy>0 else 0),Vector2(3,1)),rim)

func draw_plates()->void:
	var x:=int(rail[0])*16+8
	var y:=int(rail[1])*16+7
	var w:=(int(rail[2])-int(rail[0]))*16
	var h:=(int(rail[3])-int(rail[1]))*16
	var belt:=2*(w+h)
	for j in 16:
		var t:=(rail_offset+j*belt/16)%belt
		var pos:=Vector2(x,y)
		if t<w:pos.x+=t
		elif t<w+h:pos+=Vector2(w,t-w)
		elif t<2*w+h:pos+=Vector2(w-(t-w-h),h)
		else:pos.y+=belt-t
		var glaze:=Color(["7ebf97","e1976d","90c5d2","f0ca74"][j%4])
		draw_circle(pos,7,Color("453745"))
		draw_circle(pos,6,glaze)
		draw_circle(pos,5,Color("fff2ce"))
		draw_rect(Rect2(pos-Vector2(4,2),Vector2(8,5)),Color("af8366"))
		draw_rect(Rect2(pos-Vector2(4,3),Vector2(8,4)),Color(["bc5654","ef9a4b","7ba86b"][j%3]))
		if j%3==0:draw_rect(Rect2(pos-Vector2(1,3),Vector2(2,6)),Color("435461"))
		else:draw_line(pos+Vector2(-3,-1),pos+Vector2(2,-2),Color("ffdfab"),1)
