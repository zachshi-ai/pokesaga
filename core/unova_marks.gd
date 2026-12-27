extends Node2D
## Layer below the people, updated only on a real puzzle or story change.
## The same event state drives both the passage check and the artwork.
const Gyms=preload("res://core/unova_gyms.gd")
const INK:=Color("30324a")
const GOLD:=Color("f7ca62")
const PAPER:=Color("fff0c3")
const MINT:=Color("75e3b5")
var host
var mode:=""
var phase:=-1
var seconds:=0.
var turbines:Array=[]
var panels:Dictionary={}
var lots:Array=[]

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	_process(0.)

func _process(_delta:float)->void:
	if not is_instance_valid(host) or host.is_queued_for_deletion():return
	var flags:Dictionary=host.taken
	var index:=0
	match mode:
		"ruins":
			for gate in host.map_data.warps:
				if not gate.has("ruin_key"):continue
				if gate.to.unova_requires.all(func(k):return flags.get(k,false)):index|=1<<int(gate.at[0])
		"frigate":
			if flags.get("u2_ship_switches",false):index=31
			else:
				for i in 4:
					if flags.get("u2_panel_%d"%(i+1),false):index|=1<<i
		"stalls":index=int(flags.get("us_avenue_open",0)) if flags.get("u2_badge_3",false) else 0
		"panels":index=Gyms.panel_state(panels,flags)
		"airflow","windfarm","windmill":
			seconds=fposmod(seconds+_delta,4.)
			index=floori(seconds*12.)
		"fossil":index=int(flags.get("u1_badge_2",false) and not flags.get("u1_skull_back",false))
		"soundcheck":index=int(flags.get("u2_trainer_178",false))+2*int(flags.get("u2_trainer_179",false))
		"return_ring":index=int(flags.get("u1_badge_8",false))
		"drapes":index=3 if flags.get("u1_badge_1",false) else int(flags.get("u1_curtains",0))
		"books":index=5 if flags.get("u1_badge_2",false) else int(flags.get("u1_library_books",0))
	if phase==index:return
	phase=index
	queue_redraw()

func box(x:int,y:int,w:int,h:int,c:Color)->void:
	draw_rect(Rect2(x,y,w,h),c)

func _draw()->void:
	if mode=="ruins":
		for gate in host.map_data.warps:
			if not gate.has("ruin_key"):continue
			var u:=int(gate.at[0])*16
			var v:=int(gate.at[1])*16
			var open:bool=(phase & (1<<int(gate.at[0])))!=0
			if not open:
				box(u-1,v-5,18,17,INK)
				for i in 3:
					box(u,v-4+i*5,16,4,Color("9b8171"))
					box(u,v-4+i*5,16,1,Color("dac4a4"))
					box(u+7+(i%2)*4,v-4+i*5,1,4,INK)
			box(u+6,v+10,4,3,MINT if open else GOLD)
		if phase!=0:
			box(386,178,12,12,Color("a68468"))
			box(387,179,10,10,Color("cdab87"))
			box(391,183,2,2,MINT)
		return
	if mode=="frigate":
		var switches:=preload("res://core/unova_ship.gd").SWITCHES
		var red:=Color("fa795e")
		for i in switches.size():
			var u:int=switches[i].x*16
			var v:int=switches[i].y*16
			var on:bool=(phase&(1<<i))!=0
			var hue:=MINT if on else red
			box(u+2,v+2,12,12,hue)
			box(u+3,v+3,10,10,INK)
			if on:
				for j in 3:box(u+4+j,v+7+j,2,2,hue)
				for j in 5:box(u+6+j,v+9-j,2,2,hue)
			else:
				box(u+7,v+4,2,5,GOLD)
				box(u+7,v+10,2,2,GOLD)
			box(167+i*9,17,8,7,INK)
			box(168+i*9,18,6,4,hue)
		if phase<16:
			for j in 3:
				for x in 29:
					box(170+x,29+j*6+absi(x%6-3),1,2,red)
					box(170+x,29+j*6+absi(x%6-3),1,1,GOLD)
		return
	if mode=="stalls":
		for i in lots.size():
			var u:=int(lots[i][0])*16+8
			var v:=int(lots[i][1])*16
			var open:bool=(phase&(1<<i))!=0
			if not open:
				box(u-31,v-52,62,21,INK)
				for n in range(5):
					box(u-30,v-51+4*n,60,3,Color("94a2b1"))
					box(u-29,v-51+4*n,58,1,Color("bdc4cc"))
				box(u-4,v-36,8,3,INK)
			for x in [u-43,u+38]:
				box(x,v-57,6,9,INK)
				box(x+1,v-56,4,6,MINT if open else Color("c16348"))
				box(x+2,v-55,2,2,PAPER)
			if open:
				box(u-14,v+5,28,3,MINT)
				draw_texture_rect_region(preload("res://assets/unova/stall_stock.png"),
					Rect2(u-32,v-19,64,20),Rect2(i*64,0,64,20))
			else:
				box(u-7,v-20,14,22,INK)
				box(u-6,v-19,12,19,Color("925646"))
				box(u-4,v-16,8,11,PAPER)
				box(u-3,v-14,6,1,INK)
				box(u-3,v-12,4,1,INK)
				box(u+1,v-9,2,2,Color("cc5645"))
	elif mode=="panels":
		gallery()
	elif mode=="windmill":
		for fan in turbines:
			var hub:=Vector2(fan[0],fan[1])
			var radius:=int(fan[2])
			for i in 4:
				var ray:=Vector2.from_angle(TAU*(phase/48.+i/4.)+.28)
				var wing:=ray.orthogonal()
				var frame:=PackedVector2Array()
				for pt in [Vector2(13,0),Vector2(radius,0),Vector2(radius,10),Vector2(13,7),Vector2(13,0)]:
					frame.append((hub+ray*pt.x+wing*pt.y).round())
				draw_colored_polygon(frame.slice(0,4),Color("fff0b6"))
				draw_polyline(frame,Color("79433c"),2)
				for step in range(18,radius,6):
					var knot:Vector2=(hub+ray*step).round()
					draw_line(knot,(knot+wing*(6.+step*.08)).round(),Color("cc8750"),1)
				draw_line(hub,(hub+ray*(radius+1)).round(),INK,3.5)
				draw_line(hub,(hub+ray*radius).round(),GOLD,1)
			draw_circle(hub,6,INK)
			draw_circle(hub,5,Color("bc6841"))
			draw_circle(hub,3,GOLD)
			draw_circle(hub-Vector2.ONE,1,PAPER)
	elif mode=="windfarm":
		for fan in turbines:
			var center:=Vector2(fan[0],fan[1])
			var r:=int(fan[2])
			for blade in 3:
				var dir:=Vector2.from_angle(TAU*(phase/48.+blade/3.+fmod(center.x,29.)/29.))
				var v:=dir.orthogonal()
				var pts:=PackedVector2Array()
				for pt in [Vector2(3,0),Vector2(r,-1),Vector2(r,1),Vector2(13,5),Vector2(5,3)]:
					pts.append((center+dir*pt.x+v*pt.y).round())
				draw_colored_polygon(pts,Color("fcf1cb"))
				draw_line(pts[3],pts[2],Color("817583"),1.5)
				draw_line((center+dir*(r-7)+v).round(),(center+dir*(r-2)).round(),Color("c75545"),2.8)
			draw_circle(center,5,INK)
			draw_circle(center,4,Color("fff2cf"))
			draw_circle(center,2,Color("c54c40"))
	elif mode=="airflow":
		for fan in turbines:
			var center:=Vector2(fan[0],fan[1])
			var radius:=int(fan[2])
			for i in 4:
				var ray:=Vector2.from_angle(TAU*(phase/48.+i/4.))
				var across:=ray.orthogonal()
				var blade:=PackedVector2Array()
				for a in [Vector2(4,1),Vector2(radius-6,2),Vector2(radius-10,9),Vector2(5,5)]:
					blade.append((center+ray*a.x+across*a.y).round())
				draw_colored_polygon(blade,Color("66899f"))
				draw_polyline(blade,Color("b2c4ca"))
			draw_circle(center,6,INK)
			draw_circle(center,5,Color("d86746"))
			draw_circle(center-Vector2.ONE,2,GOLD)
			for i in 3:
				var offset:=posmod(phase*3+11*i,46)
				draw_line(center+Vector2(-10+i*10,radius+offset),center+Vector2(-10+i*10,radius+offset+6),Color("bfffff",.6))
	elif mode=="soundcheck":
		for i in 2:
			var x:=27 if i==0 else 228
			var live:bool=(phase & (1<<i))==0
			for j in 7:
				box(x,74-j*3,15,2,(GOLD if j<5 else Color("ff8068")) if live else INK)
			box(x,77,15,2,INK if live else MINT)
		if phase==3:box(127,75,18,2,MINT)
	elif mode=="return_ring":
		var c:=MINT if phase==1 else Color("ed8264")
		draw_circle(Vector2(504,808),5,INK)
		box(501,807,6,2,c)
		if phase==1:box(503,805,2,6,c)
	elif mode=="drapes":
		for i in 3:
			var y:int=(Gyms.CURTAIN_Y[i]-2)*16
			if phase<=i:
				box(176,y-15,48,31,Color("692d47"))
				for j in 6:
					box(177+j*8,y-13,5,26,Color("af3b46"))
					box(178+j*8,y-13,1,23,Color("e7664e"))
				box(176,y+11,48,2,GOLD)
				box(199,y-13,2,27,Color("452a43"))
			else:
				for x in [177,219]:box(x,y-2,4,4,MINT)
				box(Gyms.SOLUTION_X[i]*16+3,y+46,10,2,MINT)
	elif mode=="books":
		for i in Gyms.BOOKS.size():
			var x:int=Gyms.BOOKS[i][0]*16
			var y:int=Gyms.BOOKS[i][1]*16
			var tint:=MINT if i<phase else GOLD if i==phase else PAPER
			box(x+3,y+4,11,7,INK)
			box(x+4,y+5,9,5,tint)
			box(x+8,y+6,1,4,INK)
			if i==phase:
				box(x+6,y+10,3,4,Color("c04649"))
		if phase<5:
			# Spines close over the stair until the final button is found.
			box(192,144,16,16,Color("614051"))
			for k in 4:
				box(193+4*k,147,3,11,Color("bb6e53") if k%2 else Color("5d8ca1"))
				box(193+4*k,149,3,1,GOLD)
			box(192,144,16,2,Color("deb477"))
		else:
			box(193,145,14,2,MINT)
	elif mode=="fossil" and phase==1:
		# Keep the plinth, remove the stolen portion of the local exhibit.
		box(173,285,14,18,Color("9f4542"))
		box(187,290,3,9,Color("9f4542"))
		for x in range(173,189,4):box(x,303,2,1,GOLD)
		box(178,295,3,4,GOLD)
		box(178,300,3,2,GOLD)


func gallery()->void:
	var count:int=panels.sensors.size()
	var frost:=count==3
	var left:=int(panels.gate[0])*16
	var right:=(int(panels.gate[2])+1)*16
	var y:=int(panels.gate[1])*16
	var x:=(left+right)/2
	var shade:=Color("567fb6") if frost else Color("b76839")
	if phase!=(1<<count)-1:
		box(left,y-5,right-left,20,INK)
		box(left+1,y-4,right-left-2,18,shade)
		for a in range(left+2,right-1,7):
			box(a,y+3,4,11,INK)
			box(a+1,y+3,1,11,GOLD)
		box(left,y-4,right-left,6,INK)
	for a in [left-5,right]:
		box(a,y-8,5,24,INK)
		box(a+1,y-6,3,20,shade)
		box(a+1,y-5,3,5,PAPER)
	for i in count:
		var on:bool=(phase & (1<<i))!=0
		var u:=int(panels.sensors[i][0])*16+8
		var v:=int(panels.sensors[i][1])*16+8
		if phase!=(1<<count)-1:box(x-count*3+i*6,y-3,4,3,MINT if on else GOLD)
		draw_arc(Vector2(u,v),11. if frost else 8.,0.,TAU,12,MINT if on else GOLD,2.)
		if on:
			draw_circle(Vector2(u,v),6,INK)
			draw_polyline(PackedVector2Array([Vector2(u-4,v),Vector2(u-1,v+3),Vector2(u+4,v-3)]),MINT,2.)
		elif not frost:
			draw_circle(Vector2(u,v+1),4,GOLD)
			box(u-1,v-5,3,4,PAPER)
