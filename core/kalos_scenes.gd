extends Control
## Effects laid over the native field while Shauna and AZ finish their stories.
var elapsed:=0.0
const BURSTS:=[
	[.2,Vector2(.28,.31),Color("#ffba84")],
	[.85,Vector2(.67,.23),Color("#a7ddff")],
	[1.25,Vector2(.46,.18),Color("#ffd881")],
	[1.85,Vector2(.73,.35),Color("#ecb9ee")],
	[2.05,Vector2(.23,.18),Color("#c1eda7")]
]

func _process(delta:float)->void:
	elapsed+=delta
	queue_redraw()

func _draw()->void:
	var veil:=clampf(minf(elapsed*2.5,(3.35-elapsed)*2.5),0,1)
	var unit:=maxf(1.,roundf(size.y/150.))
	var spark:=Vector2.ONE*unit
	draw_rect(Rect2(Vector2.ZERO,size),Color(.06,.08,.24,veil*.48))
	# Keep faces readable. Only the sky and distant trees get the
	# extra dark band. Each shell rises from behind the garden.
	for i in 9:
		draw_rect(Rect2(0,0,size.x,size.y*(.24+i*.044)),Color(.06,.07,.25,veil*.045))
	for index in BURSTS.size():
		var burst:Array=BURSTS[index]
		var t:float=elapsed-float(burst[0])
		if t<0 or t>1.22:continue
		var center:Vector2=burst[1]*size
		var color:Color=burst[2]
		if t<.22:
			for j in 10:
				var f:=clampf(t/.22-j*.035,0.,1.)
				var shell:=center+Vector2((1.-f)*size.x*(.51-burst[1].x),(.54*size.y-center.y)*(1.-f))
				draw_rect(Rect2(shell.round(),spark*1.4),Color(color.lerp(Color.WHITE,.5),1.-j*.1))
			continue
		t-=.22
		var flash:=1.-smoothstep(.0,.14,t)
		if flash>0:
			draw_rect(Rect2(Vector2.ZERO,size),Color(color,flash*.085))
			for j in 5:draw_circle(center,(4.+j*3)*unit,Color(color,.115*flash))
		var scale:=size.y*(.144 if index%2 else .171)
		for ring in 2:
			var count:=24 if not ring else 13
			var hue:=color if not ring else Color("#ffdc88").lerp(color,.18)
			for i in count:
				var dir:=Vector2.from_angle(TAU*i/count+ring*.34+index*.48)
				var stroke:=scale*(1.-ring*.46)*(1.-(i%3)*.05)
				var alpha:=1.-smoothstep(.55,1.,t+.025*(i%6))
				if alpha<=.0:continue
				for j in range(8,-1,-1):
					var u:=maxf(0,t-float(j)*.017)
					var p:=center+dir*stroke*(1.-pow(1.-u,3.))+Vector2.DOWN*size.y*u*u*.112
					var fade:=alpha*(1.-j*.107)
					var tint:=hue.lerp(Color.WHITE,.64 if not j else .04)
					if not j and not ring and (i%3==0 or t<.18):
						draw_rect(Rect2(p.round()-spark,spark*3),Color(tint,fade*.28))
					draw_rect(Rect2(p.round(),spark),Color(tint,fade))
					if not j and i%4==0 and sin(33.*t+i)>.24:
						draw_rect(Rect2(p.round()-Vector2(unit,0),Vector2(unit*3,unit)),Color(tint,fade))
						draw_rect(Rect2(p.round()-Vector2(0,unit),Vector2(unit,unit*3)),Color(tint,fade))

class Prisms extends Node2D:
	var age:=0.0
	func _process(delta:float)->void:
		age+=delta
		queue_redraw()
	func _draw()->void:
		# Pixel glints run up the ribs of the real field sprite.
		for row in [[-22,239],[22,239],[0,250],[-42,209],[42,209],[0,152],[-14,126],[14,126],[0,78],[0,44],[0,9]]:
			var t:=age-(250.-float(row[1]))/260.
			if t<0. or t>0.57:continue
			var pos:=Vector2(row[0],row[1])
			var alpha:=sin(t*PI/.57)
			var tint:=Color(1.,.97,.63,alpha)
			var size:=roundi(alpha*(13. if row[1]==9 else 7.))
			for r in [3,6,9,12]:draw_circle(pos,r,Color(1.,.84,.44,alpha*.07))
			for q in [Vector2.RIGHT,Vector2.DOWN]:
				draw_line(pos-q*size,pos+q*size,tint)
			draw_rect(Rect2(pos-Vector2.ONE,Vector2(3,3)),Color(1.,1.,1.,alpha))

static func panorama(g,ignite:bool)->void:
	var w=g.world
	var cam:Camera2D=w.cam
	if not w.map_data.get("hoenn_art",{}).has("prism_tower") or cam==null:return
	var door:=Vector2.ZERO
	for link in w.map_data.warps:
		if link.to.map=="kalos_tower":
			door=Vector2(int(link.at[0])*16+8,(int(link.at[1])+1)*16)
			break
	if door==Vector2.ZERO:return
	var start:=cam.offset
	var zoom:=cam.zoom
	var aim:=door-Vector2(0,150)-cam.position
	var reveal:Tween=g.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	reveal.tween_property(cam,"offset",aim,.88)
	reveal.parallel().tween_property(cam,"zoom",Vector2.ONE,.88)
	reveal.tween_interval(.26)
	await reveal.finished
	if ignite:
		w._rebuild(g._flags().merged({"k_prism":true},true))
		cam.offset=aim
		cam.zoom=Vector2.ONE
		var spark:=Prisms.new()
		spark.position=door-Vector2(0,302)
		spark.z_index=1800
		w.add_child(spark)
		await g.get_tree().create_timer(1.66).timeout
		spark.queue_free()
	else:
		await g.get_tree().create_timer(1.55).timeout
	var settle:Tween=g.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	settle.tween_property(cam,"offset",start,.76)
	settle.parallel().tween_property(cam,"zoom",zoom,.76)
	await settle.finished

static func play(g,kind:String) -> void:
	g.panel_open+=1
	g._escort_active=true
	g.held_dir=""
	g.run_held=false
	g._set_hud_visible(false)
	if kind in ["prism","overlook"]:
		await panorama(g,kind=="prism")
	elif kind=="fireworks":
		var fireworks=load("res://core/kalos_scenes.gd").new()
		g.menu_layer.add_child(fireworks)
		fireworks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		fireworks.mouse_filter=Control.MOUSE_FILTER_IGNORE
		await g.get_tree().create_timer(3.35).timeout
		fireworks.queue_free()
	else:
		# The eternal-flower form descends to AZ, separate from the five wild flower colours.
		var feet:=Vector2(g.world.player_pos*16+Vector2i(8,8))
		for npc in g.world.npcs:
			if npc.get("name","")=="ＡＺ":
				feet=Vector2(int(npc.at[0])*16+8,int(npc.at[1])*16+6)
				break
		var flower:=Sprite2D.new()
		flower.texture=preload("res://assets/mon/forms/670_floette_eternal.png")
		flower.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		flower.scale=Vector2.ONE*.45
		flower.z_index=1800
		g.world.add_child(flower)
		flower.position=feet+Vector2(28,-100)
		var flight: Tween=g.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		flight.tween_property(flower,"position",feet+Vector2(-5,-57),.75)
		flight.tween_property(flower,"position",feet+Vector2(15,-15),.85)
		flight.tween_interval(1.0)
		await flight.finished
		flower.queue_free()
	g.panel_open-=1
	g._escort_active=false
	g._set_hud_visible(true)
	if kind!="overlook":g._story_step()
