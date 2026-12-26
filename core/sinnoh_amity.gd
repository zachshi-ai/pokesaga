extends RefCounted
const Fashion := preload("res://core/sinnoh_contests.gd")
const Cast := preload("res://core/sinnoh_cast.gd")
const POOLS := [[390,391,392],[393,394,395],[387,388,389],[54,427,425],[25,35,417,440],[39,255,300,285]]
const BERRIES := ["magost","cornn","rabuta","nomel","spelon","pamtre","watmel","durin","belue"]
const BERRY_ROLLS := [20,35,50,65,72,79,86,93,100]
const ACCESSORY_ROLLS := [15,30,45,60,70,80,88,93,98,100]
const PARK := "MAP_HEADER_AMITY_SQUARE"
const WALKER := "s_square_walker"

class WalkerSprite extends Sprite2D:
	var origin:Vector2i
	var goal:Vector2i
	var key:=""
	var gaze:=""
	var motion:=""
	var stride:=1
	var last_pose:=""
	var passing:=false

	func _process(_delta:float)->void:
		if get_parent().map_data.get("source_id","")!=PARK:queue_free()
		else:sync()

	func sync()->void:
		# Follow the same pixel clock as the lead, including B, frame
		# carry and a sudden stop. No independent tween to outlive a warp.
		var w=get_parent()
		var t:=1.0
		if w.walking and origin!=goal and goal==Vector2i(w.anim_from):
			t=clampf(w.anim_from.distance_to(w.render_pos),0.,1.)
		var moving:=t<1.0
		var face:=motion if moving else gaze
		var beat:=stride if moving and t>0.05 and t<0.75 else 0
		var pose:=key+face+str(beat)
		if last_pose!=pose:
			last_pose=pose
			Cast.draw(self,key,face,beat)
			offset=Vector2(-texture.get_width()/2,-texture.get_height())
		position=(Vector2(origin).lerp(Vector2(goal),t)*16).round()+Vector2(8,16)
		# When the two exchange places, the partner slips around the
		# player's shoulder and hops. They still stop on adjacent cells.
		if passing and moving:
			var lift:=roundf(4*t*(1-t)*8)
			var step:=goal-origin
			position+=Vector2(-step.y*lift,step.x*lift*0.5-lift)
		z_index=w.Z_ACTOR+floori((position.y-16)/16.)*2

static func vector(at:Array)->Vector2i:
	return Vector2i(int(at[0]),int(at[1]))

static func return_to_bank(world,pos:Vector2i,state:Dictionary)->Vector2i:
	# Pre-promenade saves may be afloat in the ornamental pond. Only
	# these saves move, to the nearest western landing on the same walk.
	var pond:Array=world.map_data.physics.get("garden_pool",[])
	if pos.y<0 or pos.y>=pond.size() or pos.x<0 or pos.x>=pond[pos.y].size() or not pond[pos.y][pos.x]:return pos
	var land:=Vector2i(15,41)
	for t in [Vector2i(23,32),Vector2i(30,29),Vector2i(35,30),Vector2i(35,37),
			Vector2i(27,40),Vector2i(37,39),Vector2i(42,37),Vector2i(41,43),Vector2i(20,41)]:
		if t.distance_squared_to(pos)<land.distance_squared_to(pos) and not world.is_blocked(t):
			land=t
	if not state.is_empty():
		for dir in [Vector2i.UP,Vector2i.LEFT,Vector2i.DOWN,Vector2i.RIGHT]:
			var q:Vector2i=land+dir
			if world.is_blocked(q):continue
			state.player=[land.x,land.y]
			state.buddy=[q.x,q.y]
			break
	return land

static func surface(g,landing:Array)->void:
	var state:Dictionary=g._flags().get(WALKER,{})
	if state.is_empty():return
	g._guard_warp_input()
	g.run_held=false
	g.world.facing="down"
	g.world.warp_to(vector(landing))
	state.player=landing.duplicate()
	state.buddy=[int(landing[0]),int(landing[1])-1]
	draw(g,state)

static func waystone(flags: Dictionary) -> String:
	var walker: Dictionary=flags.get(WALKER,{})
	if walker.is_empty():return "和伙伴一起散步时，脚印石会记下你们走过的步数。"
	var count:=clampi(int(walker.steps),0,200)
	if count>=200:return "已经一起走了２００步！%s凑过来了，转过身和它说说话吧。"%walker.name
	return "和%s一起走了 %d 步，再走 %d 步就可以回头看看它捡到了什么。"%[walker.name,count,200-count]

static func step(g, kind: String, ctx: Dictionary) -> Dictionary:
	var state: Dictionary=g._flags().get(WALKER,{})
	var pos: Vector2i=g.world.player_pos
	var action := ""
	if kind=="field" and not state.is_empty() and ctx.at==vector(state.buddy):
		action="talk"
	elif kind in ["step","map_enter"]:
		if state.is_empty() and pos in [Vector2i(12,46),Vector2i(51,46)]:action="choose"
		elif not state.is_empty():
			if pos in [Vector2i(12,47),Vector2i(51,47)]:action="leave"
			else:
				var hut:Array=Fashion.data().huts.get("%d,%d"%[pos.x,pos.y],[])
				if kind=="map_enter":
					# A saved step on a trigger should finish the jump once.
					if not hut.is_empty():surface(g,hut)
					else:draw(g,state)
				elif vector(state.player)!=pos:
					var prev:=vector(state.buddy)
					state.steps=mini(200,int(state.steps)+1)
					state.buddy=state.player
					state.player=[pos.x,pos.y]
					if not hut.is_empty() and not g.world.walking:surface(g,hut)
					else:
						draw(g,state,prev)
						if not hut.is_empty():g.world.pending_warp={"amity_hut":hut}
	if action.is_empty():return {}
	return {"id":"s_amity_interaction","once":false,"steps":[{"sinnoh_amity":action}]}

static func direction(dir:Vector2i)->String:
	if dir.x!=0:return "right" if dir.x>0 else "left"
	return "down" if dir.y>0 else "up"

static func draw(g,state:Dictionary,from:=Vector2i(-1,-1))->void:
	var sprite:WalkerSprite=g.world.get_node_or_null("AmityCompanion")
	if not is_instance_valid(sprite):
		sprite=WalkerSprite.new()
		sprite.name="AmityCompanion"
		sprite.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		sprite.centered=false
		g.world.add_child(sprite)
	var pos:=vector(state.buddy)
	var player:Vector2i=g.world.player_pos
	sprite.goal=pos
	sprite.origin=from if from.distance_squared_to(pos)==1 else pos
	sprite.passing=player==from
	sprite.key=state.gfx
	sprite.motion=direction(pos-sprite.origin)
	sprite.gaze=direction(player-pos)
	if from.x>=0:sprite.stride=3-sprite.stride
	sprite.sync()

static func remove_sprite(g) -> void:
	var sprite=g.world.get_node_or_null("AmityCompanion")
	if is_instance_valid(sprite):g.world.remove_child(sprite);sprite.queue_free()

static func stop(g) -> void:
	g._flags().erase(WALKER)
	remove_sprite(g)
	g._persist()

static func roll(g, limits: Array) -> int:
	var x:int=g.rng.randi_range(0,99)
	for i in limits.size():
		if x<int(limits[i]):return i
	return limits.size()-1

static func next_pickup(g,state: Dictionary) -> void:
	var table: Array=Fashion.data().amity[int(state.pool)]
	state.accessory=int(table[roll(g,ACCESSORY_ROLLS)])
	state.berry=BERRIES[roll(g,BERRY_ROLLS)]
	state.prefers_item=g.rng.randi_range(0,4)==0

static func handle(g,action: String) -> void:
	if action=="leave":
		stop(g)
		g._dialog(["散步结束。欢迎再带伙伴来玩。"],"接待员").closed.connect(g._story_step,CONNECT_ONE_SHOT)
		return
	if action=="talk":
		var state: Dictionary=g._flags()[WALKER]
		var line: String=state.name+"开心地跟在你身旁。"
		if int(state.steps)>=200:
			var id:=int(state.accessory)
			var stock: Dictionary=Fashion.case(g).get_or_add("accessories",{})
			var picked: String
			if not state.prefers_item and int(stock.get(str(id),0))<Fashion.capacity(id):
				picked=Fashion.data().accessories[id]
				stock[str(id)]=int(stock.get(str(id),0))+1
			else:
				picked=g.get_node("/root/Data").berry_name(state.berry)
				g._give_bag_item(picked,"berry","",state.berry)
			state.steps=0
			next_pickup(g,state)
			g._persist()
			line="%s把捡到的%s交给了你。"%[state.name,picked]
		g._dialog([line],state.name).closed.connect(g._story_step,CONNECT_ONE_SHOT)
		return
	var choices:=[];var entrants:=[]
	for mon in g.save_data.party:
		if mon.is_empty() or mon.get("egg",false):continue
		for i in POOLS.size():
			if int(mon.species_id) in POOLS[i] and (i!=5 or g._flags().get("s_national_dex",false)):
				choices.append(mon.name)
				entrants.append({"mon":mon,"pool":i})
	if choices.is_empty():
		g.world.warp_to(g.world.player_pos+Vector2i.DOWN)
		g._dialog(["请带皮卡丘、皮皮、可达鸭、帕奇利兹、飘飘球、卷卷耳、小福蛋，或神奥最初伙伴的任一进化阶段来散步。"],"接待员").closed.connect(g._story_step,CONNECT_ONE_SHOT)
		return
	g._pick("想和谁一起逛互动广场？",choices,func(i):
		var mon: Dictionary=entrants[i].mon
		var p: Vector2i=g.world.player_pos
		var state: Dictionary={"name":mon.name,"species":mon.species_id,"gfx":g.get_node("/root/Data").species_of(mon.species_id).key.to_lower(),"pool":entrants[i].pool,"steps":0,"player":[p.x,p.y],"buddy":[p.x,p.y+1]}
		next_pickup(g,state)
		g._flags()[WALKER]=state
		draw(g,state);g._persist();g._story_step(),
		func():g.world.warp_to(g.world.player_pos+Vector2i.DOWN);g._story_step())

static func gift(g) -> void:
	var day:=Time.get_date_string_from_system()
	var flags: Dictionary=g._flags()
	if flags.get("s_square_gift_day","")==day:g._dialog(["今天的礼物已经交给你了。明天再来吧。"]);return
	if flags.get("s_square_offer_day","")!=day:
		flags.s_square_offer_day=day
		flags.s_square_offer=g.rng.randi_range(0,Fashion.data().park_gifts.size()-1)
		g._persist()
	var offer=Fashion.data().park_gifts[int(flags.s_square_offer)]
	var berry:=offer is String
	var nm: String=g.get_node("/root/Data").berry_name(offer) if berry else Fashion.data().accessories[int(offer)]
	g._pick("今天的礼物是%s。要收下吗？"%nm,["收下","下次再说"],func(i):
		if i!=0:return
		if berry:g._give_bag_item(nm,"berry","",offer)
		else:
			var stock: Dictionary=Fashion.case(g).get_or_add("accessories",{})
			var key:=str(int(offer))
			if int(stock.get(key,0))>=Fashion.capacity(int(offer)):g._dialog(["饰品盒里已经装不下了。"]);return
			stock[key]=int(stock.get(key,0))+1
		flags.s_square_gift_day=day;g._persist();g._dialog(["收到了%s。"%nm]))
