extends Control
## Two Island single-device practice with an NPC teammate.
signal completed(points: int, streak: int)
signal input_slot(slot: int)
var online:=false
var network_berries: Array=[]
var friend_height:=0.0
var mode: String
var sprite: Texture2D
var companion: Texture2D
var speed_class: String
var score:=0
var streak:=0
var best_streak:=0
var misses:=0
var elapsed:=0.0
var cycle:=1.65
var takeoff:=-1.0
var lane:=1
var shade:=0
var picked:=false
var done:=false
var running:=false
var hud:=Label.new()
var hint:=Label.new()
var buttons:=HBoxContainer.new()
var rng: RandomNumberGenerator
const UI:=preload("res://core/field_ui.gd")
const Art:=preload("res://core/dex_art.gd")
const SKY:=Color("#a3dde7")
const SAND:=Color("#f3d691")
const RAMPS:=[Color("#3887c5"),Color("#69a24a"),Color("#ec933c")]

func setup(kind: String, sid: int, jump_type: String, random: RandomNumberGenerator) -> void:
	mode=kind
	speed_class=jump_type
	rng=random
	sprite=Art.texture(sid,"",false)
	companion=Art.texture(25 if mode=="jump" else 85,"",false)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	hud.add_theme_font_size_override("font_size",16)
	hud.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	hud.offset_top=6
	hint.add_theme_font_size_override("font_size",14)
	hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	hint.offset_top=-98
	hint.offset_bottom=-64
	hint.text="轻触下方按钮开始练习"
	add_child(buttons)
	buttons.alignment=BoxContainer.ALIGNMENT_CENTER
	buttons.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	buttons.add_theme_constant_override("separation",6)
	buttons.offset_top=-62
	buttons.offset_bottom=-9
	var actions=["起跳"] if mode=="jump" else ["左","中","右"]
	for i in actions.size():
		var b:=UI.button(actions[i],press.bind(i),true)
		b.add_theme_font_size_override("font_size",17)
		b.custom_minimum_size=Vector2(365 if mode=="jump" else 117,50)
		buttons.add_child(b)
	var end:=UI.button("结束",finish)
	end.custom_minimum_size.x=86
	buttons.add_child(end)
	update_hud()

func update_hud() -> void:
	var title="宝可梦跳绳" if mode=="jump" else "嘟嘟利摘树果"
	hud.text="%s　%d 分　%s"%[title,score,"连跳 %d"%streak if mode=="jump" else "掉落 %d / 10"%misses]

func press(slot: int) -> void:
	if done:return
	if online:
		input_slot.emit(slot)
		return
	if not running:
		running=true
		hint.text="藤蔓落下前起跳。两只同时在最高处可加分。" if mode=="jump" else "树果进入亮框时，点左、中或右。"
		return
	if mode=="jump":
		if takeoff<0 or elapsed-takeoff>air_time():takeoff=elapsed
	elif slot==lane and not picked and elapsed/cycle>=0.70 and elapsed<cycle:
		picked=true
		score+=[10,30,50][shade]
		streak+=1
		best_streak=maxi(best_streak,streak)
	update_hud()
	queue_redraw()

func air_time() -> float:
	return {"FAST":0.58,"SLOW":0.87}.get(speed_class,0.72)

func _process(delta: float) -> void:
	if done or not running:return
	var prev:=elapsed
	elapsed+=delta
	if mode=="jump" and prev<cycle*0.85 and elapsed>=cycle*0.85:
		var progress:=(elapsed-takeoff)/air_time()
		if takeoff<0 or progress<=0 or progress>=1:
			finish()
			return
		score+=10
		if absf(progress-0.5)<0.15:score+=50
		streak+=1
		best_streak=maxi(best_streak,streak)
	elif mode!="jump" and elapsed>=cycle and not picked:
		misses+=1
		streak=0
		score=maxi(0,score-50)
		if misses>=10:
			finish()
			return
	if elapsed>=cycle:
		elapsed=fmod(elapsed,cycle)
		takeoff=-1
		picked=false
		lane=rng.randi_range(0,2)
		shade=rng.randi_range(0,2)
		cycle=maxf(0.7,cycle-0.018)
	update_hud()
	queue_redraw()

func finish() -> void:
	if done:return
	done=true
	completed.emit(score,best_streak)

func fruit_at(x:float,t:float,palette:int)->void:
	if t<0. or palette<0 or palette>=RAMPS.size():return
	var point:=Vector2(x,55+t*148.)
	draw_circle(point,12,UI.INK)
	draw_circle(point,10,RAMPS[palette])
	draw_circle(point-Vector2(3,3),3,UI.CARD)
	draw_line(point-Vector2(1,11),point+Vector2(4,-17),UI.INK,3)
	draw_line(point-Vector2(0,12),point+Vector2(-9,-16),Color("#339768"),5)

func _draw() -> void:
	var h:=size.y
	var w:=size.x
	var ground:=h*.65
	draw_rect(Rect2(Vector2.ZERO,size),UI.INK)
	draw_rect(Rect2(0,36,480,112),SKY)
	for x in [20,191,353]:
		draw_rect(Rect2(x,72,81,7),Color("#f4ffef"))
		draw_rect(Rect2(x+22,64,39,9),Color("#f4ffef"))
	for x in range(-8,490,16):
		var top:=111+roundf(6.*sin(x/16.)+10.*sin(x/36.))
		draw_rect(Rect2(x,top,16,151-top),Color("#69b499"))
		draw_rect(Rect2(x,top,16,5),Color("#85c998"))
	draw_rect(Rect2(0,139,480,32),Color("#43b7c1"))
	for x in range(0,475,56):
		draw_rect(Rect2(x+4,143+x%12,26,3),Color("#92e1d8"))
	draw_rect(Rect2(0,165,480,55),SAND)
	draw_rect(Rect2(0,161,480,5),Color("#fff1cb"))
	for x in range(10,472,24):
		draw_rect(Rect2(x,170+x%19,6,3),Color("#ddb77c"))
	for j in 2:
		var x:=(58+j*364) if mode=="jump" else (13+j*454)
		draw_rect(Rect2(x-5,50,10,161),Color("#9b6840"))
		draw_rect(Rect2(x-3,50,4,155),Color("#dca66d"))
		draw_rect(Rect2(x-9,53,18,7),UI.INK)
		draw_circle(Vector2(x,51),8,UI.SUN)
	var t:=elapsed/cycle
	if mode=="jump":
		for x in [189,289]:
			draw_rect(Rect2(x-32,202,64,6),Color("#cb9e69"))
		var arc:=0.0
		if takeoff>=0:arc=maxf(0,sin(clampf((elapsed-takeoff)/air_time(),0,1)*PI))*h*0.21
		var npc_arc:=(friend_height if online else maxf(0,1.0-absf(t-0.85)*4))*h*0.21
		var nodes:=PackedVector2Array()
		for j in 33:
			var x:=float(j)/32
			nodes.append(Vector2(58+364*x,ground-h*0.23+sin(PI*x)*cos((t-0.85)*TAU)*h*0.23))
		var behind:=t<.35 or t>=.85
		if behind:rope(nodes)
		if sprite:draw_texture_rect(sprite,Rect2(w*0.53,ground-63-arc,68,68),false)
		if companion:draw_texture_rect(companion,Rect2(w*0.33,ground-56-npc_arc,62,62),false)
		if not behind:rope(nodes)
	else:
		if companion:draw_texture_rect(companion,Rect2(22,ground-73,75,75),false)
		if sprite:draw_texture_rect(sprite,Rect2(382,ground-73,76,76),false)
		var columns:=[134,240,346]
		for x in columns:
			draw_rect(Rect2(x-29,39,58,171),Color("#233b4340"))
			draw_rect(Rect2(x-29,158,58,52),Color("#fff2c5"))
			draw_rect(Rect2(x-29,158,58,52),UI.GREEN,false,3)
			draw_line(Vector2(x-23,188),Vector2(x+23,188),Color("#dbb77b"),2)
		if online:
			for fruit in network_berries:
				if int(fruit[0]) in [0,1,2]:fruit_at(columns[int(fruit[0])],float(fruit[1]),int(fruit[2]))
		elif not picked:fruit_at(columns[lane],t,shade)

func rope(points:PackedVector2Array)->void:
	draw_polyline(points,Color("#73453b"),7,true)
	draw_polyline(points,UI.SUN,3,true)
