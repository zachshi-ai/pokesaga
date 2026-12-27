extends RefCounted

const FOSSILS := ["SKULL_FOSSIL","ARMOR_FOSSIL","HELIX_FOSSIL","DOME_FOSSIL","OLD_AMBER","ROOT_FOSSIL","CLAW_FOSSIL"]
const STONES := ["FIRE_STONE","WATER_STONE","LEAF_STONE","THUNDER_STONE","HARD_STONE","EVERSTONE","HEART_SCALE","REVIVE","STAR_PIECE","ODD_KEYSTONE"]

static func greet(g,state:Dictionary) -> bool:
	if state.get("greeted",false):return false
	state.greeted=true
	g._flags().s_underground_greetings=int(g._flags().get("s_underground_greetings",0))+1
	g._persist()
	return true

static func enter(g) -> void:
	var state: Dictionary=g.save_data.get_or_add("sinnoh_underground",{})
	if state.is_empty():
		state.greeted=false
	g._pick("地下通道",["步行探矿","调查岩壁","与地下探险者打招呼","回到地面"],func(i):
		if i==0:
			var walk=load("res://scenes/underground_walk.gd").new()
			walk.begin(g)
		elif i==1:dig(g)
		elif i==2:
			greet(g,state)
			g._dialog(["地下的探险者向你打了招呼。","回到地面再次进入，才会遇到下一位探险者。"],"地下通道").closed.connect(func():enter(g))
		else:
			g.save_data.erase("sinnoh_underground")
			g._persist())

static func dig(g,resume:=Callable()) -> void:
	var state: Dictionary=g.save_data.sinnoh_underground
	if not state.has("wall"):
		var keys:=STONES.duplicate()
		keys.append_array(FOSSILS if g._flags().get("s_national_dex",false) else ["SKULL_FOSSIL","ARMOR_FOSSIL"])
		var covered: Array=[]
		for i in 20:covered.append(g.rng.randi_range(1,3))
		var gems: Dictionary={}
		while gems.size()<3:
			gems[str(g.rng.randi_range(0,19))]=keys[g.rng.randi_range(0,keys.size()-1)]
		state.wall={"layers":covered,"rewards":gems,"hits":15,"hammer":false}
		g._persist()
	var wall:Dictionary=state.wall
	var return_to_field:=func():
		if resume.is_valid():resume.call(int(wall.hits)<15)
		else:enter(g)
	var ui:=ColorRect.new()
	ui.color=Color("#14232b")
	g.menu_layer.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	g.panel_open+=1
	g._set_hud_visible(false)
	var title:=Label.new()
	ui.add_child(title)
	title.position=Vector2(12,5)
	title.size=Vector2(456,23)
	title.add_theme_color_override("font_color",Color("#ffdfa3"))
	title.add_theme_font_size_override("font_size",14)
	var status:=Label.new()
	ui.add_child(status)
	status.position=Vector2(117,5)
	status.size=Vector2(350,23)
	status.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	status.add_theme_font_size_override("font_size",13)
	status.add_theme_color_override("font_color",Color("#adecd6"))
	var bars:=[]
	for i in 15:
		var segment:=ColorRect.new()
		segment.position=Vector2(12+i*30.6,31)
		segment.size=Vector2(28,6)
		ui.add_child(segment)
		bars.append(segment)
	var grid:=GridContainer.new()
	grid.position=Vector2(10,44)
	grid.size=Vector2(460,215)
	grid.columns=5
	grid.add_theme_constant_override("h_separation",1)
	grid.add_theme_constant_override("v_separation",1)
	ui.add_child(grid)
	var controls:=[]
	for i in 3:
		var btn:=Button.new()
		btn.position=Vector2(11+i*154,267)
		btn.size=Vector2(149,43)
		btn.focus_mode=Control.FOCUS_NONE
		btn.text=["镐　单格 −1","锤　十字 −2","离开岩壁"][i]
		btn.add_theme_font_size_override("font_size",15)
		btn.add_theme_color_override("font_color",Color("#f8fffb"))
		ui.add_child(btn)
		controls.append(btn)
	var back:Button=controls[2]
	var atlas:Texture2D=load("res://assets/visits/rock_face.png")
	var draw:=func():
		title.text="稳定度  %02d / 15"%maxi(0,int(wall.hits))
		var items:Array=wall.get("found",[])
		status.text=("获得　"+"、".join(items)+"    " if items.size()>0 else "")+"剩余宝物　%d"%wall.rewards.size()
		for k in bars.size():
			bars[k].color=Color("#34434a") if k>=wall.hits else Color("#f07358") if wall.hits<=4 else Color("#ebbc6a") if wall.hits<=8 else Color("#77dbb3")
		for k in controls.size():
			var selected:=k==int(bool(wall.hammer))
			for state_name in ["normal","hover","pressed"]:
				var look:=StyleBoxFlat.new()
				look.bg_color=Color("#226e62") if selected else Color("#233c48")
				if state_name=="pressed":look.bg_color=Color("#338372")
				look.border_color=Color("#94ebbb") if selected else Color("#668285")
				look.set_corner_radius_all(9)
				look.set_border_width_all(2 if selected else 1)
				controls[k].add_theme_stylebox_override(state_name,look)
		for i in grid.get_child_count():
			var cell:Button=grid.get_child(i)
			var n:=int(wall.layers[i])
			var style:=StyleBoxTexture.new()
			style.texture=atlas
			style.region_rect=Rect2(((i*7+i/5)%4)*48,n*26,48,26)
			cell.add_theme_stylebox_override("normal",style)
			cell.add_theme_stylebox_override("disabled",style)
			cell.disabled=n==0
			for key in ["hover","pressed"]:
				var lit:StyleBoxTexture=style.duplicate()
				lit.modulate_color=Color("#beded0") if key=="pressed" else Color("#fff4da")
				cell.add_theme_stylebox_override(key,lit)
			cell.text=str(n) if n else ("◆" if wall.get("finds",{}).has(str(i)) else "")
			cell.add_theme_color_override("font_disabled_color",Color("#ffd751"))
	var close:=func():
		if ui.is_queued_for_deletion():return
		ui.queue_free()
		g.panel_open-=1
		g._set_hud_visible(true)
	for i in 20:
		var btn:=Button.new()
		btn.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		btn.size_flags_vertical=Control.SIZE_EXPAND_FILL
		btn.focus_mode=Control.FOCUS_NONE
		btn.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		btn.add_theme_font_size_override("font_size",16)
		btn.add_theme_color_override("font_color",Color("#fff7df"))
		btn.add_theme_color_override("font_outline_color",Color("#322335"))
		btn.add_theme_constant_override("outline_size",4)
		grid.add_child(btn)
		btn.pressed.connect(func():
			if int(wall.hits)<=0 or wall.rewards.is_empty():return
			if int(wall.layers[i])==0:return
			wall.hits=int(wall.hits)-(2 if wall.hammer else 1)
			var offsets: Array=[Vector2i.ZERO,Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT] if wall.hammer else [Vector2i.ZERO]
			for offset in offsets:
				var p:=Vector2i(i%5,i/5)+Vector2i(offset)
				if p.x<0 or p.x>=5 or p.y<0 or p.y>=4:continue
				var j:=p.y*5+p.x
				wall.layers[j]=maxi(0,int(wall.layers[j])-(2 if j==i else 1))
				if int(wall.layers[j])==0 and wall.rewards.has(str(j)):
					var key:=str(wall.rewards[str(j)])
					wall.rewards.erase(str(j))
					var side=load("res://core/sinnoh_side.gd")
					side.give(g,key)
					wall.get_or_add("found",[]).append(side.item_name(key))
					wall.get_or_add("finds",{})[str(j)]=true
			draw.call()
			if wall.rewards.is_empty() or int(wall.hits)<=0:
				state.erase("wall")
				close.call()
				var names:Array=wall.get("found",[])
				g._dialog(["本次挖到了%s。"%("、".join(names)) if not names.is_empty() else "岩层塌落，这面岩壁的挖掘结束了。"],"地下通道").closed.connect(return_to_field,CONNECT_ONE_SHOT)
			g._persist())
	for i in 2:
		controls[i].pressed.connect(func():
			wall.hammer=i==1
			draw.call())
	var cancel:=func():
		if ui.is_queued_for_deletion():return
		state.erase("wall")
		g._persist()
		close.call()
		return_to_field.call()
	back.pressed.connect(cancel)
	ui.set_meta("choice_back",cancel)
	draw.call()
