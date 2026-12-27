extends Node2D
## Native 16px Emerald metatiles, streamed against the game's logical map coordinates.
const ART := "res://assets/emerald/field/"
const INDEX := "res://content/emerald_fields.json"
const CELL := 16
const CHUNK := 22

static var _catalog: Dictionary = {}
static var _tiles: TileSet
static var _textures: Dictionary = {}

var world: Node2D
var extent: Vector2i
var ground_data: PackedByteArray
var above_data: PackedByteArray
var ground: TileMapLayer
var site_columns := 0
var base_sheet := 0
var above: TileMapLayer
var props_by_chunk := {}
var active := {}
var bridge: Sprite2D
var vaulted_floor: Sprite2D
var cycleway: Sprite2D
# Indexed by the player's row. Only nearby foreground sprites use a shader.
var foreground := {}
var shielding := {}
var sight: ShaderMaterial
var penumbra: ShaderMaterial
var overhang: ShaderMaterial
var shadow_models: Dictionary = {}
# Animated props share one clock. Keep the Sprite2D itself for depth and
# visibility masking. A chunk can come back at the current frame.
var cycles: Dictionary = {}
var animated: Dictionary = {}
var elapsed := 0.0
var phase := 0
var previous_focus := Vector2.INF
var current := Vector2i(-100,-100)

static func plan_for(data: Dictionary) -> Dictionary:
	# Native plans also use shared anchors for trees and loose props.
	# A save can start on any map, including before Kanto is ever loaded.
	if _catalog.is_empty():
		_catalog = JSON.parse_string(FileAccess.get_file_as_string(INDEX))
	if data.has("hoenn_art"): return data.hoenn_art
	return _catalog.maps.get("%s/%s" % [data.get("region",""),data.get("id","")], {})

# The shared atlas spans several generations. Register the cells actually
# streamed into view, including floor switches and animation frames, not the
# whole library on the first morning in the player's room.
const SHEETS:=[
	ART+"tiles.png",ART+"kanto_puzzles.png",
	"res://assets/hoenn_native/tiles.png","res://assets/hoenn_native/water.png",
	"res://assets/platinum_native/tiles.png","res://assets/unova/tiles.png"
]
static var _sources:Dictionary={}

static func _tileset() -> TileSet:
	if not _tiles:
		_tiles=TileSet.new()
		_tiles.tile_size=Vector2i(CELL,CELL)
	return _tiles

static func _source(sheet:int)->TileSetAtlasSource:
	if _sources.has(sheet):return _sources[sheet]
	var src:=TileSetAtlasSource.new()
	src.texture=load(SHEETS[sheet])
	src.texture_region_size=_tiles.tile_size
	# All field layers use nearest sampling. Avoid copying and repadding
	# an entire sheet every time a new map reveals a few more cells.
	src.use_texture_padding=false
	_tiles.add_source(src,sheet)
	_sources[sheet]=src
	return src

@warning_ignore("integer_division")
static func _paint(layer:TileMapLayer,pos:Vector2i,sheet:int,id:int)->void:
	var src:=_source(sheet)
	var columns:=src.texture.get_width()/CELL
	var coord:=Vector2i(id%columns,id/columns)
	if sheet==3:
		coord=Vector2i((id%8)*8,id/8)
	if not src.has_tile(coord):
		src.create_tile(coord)
		if sheet==3:
			src.set_tile_animation_columns(coord,8)
			src.set_tile_animation_frames_count(coord,8)
			src.set_tile_animation_speed(coord,3.75)
	layer.set_cell(pos,sheet,coord)

static func prop_texture(kind: String) -> Texture2D:
	if not _textures.has(kind):
		_textures[kind] = load(ART+kind+".png")
	return _textures[kind]

# Centre tight rooms even when they touch one edge of the parent grid.
# The empty margin is the corner of that room's own background. Sample it
# with the GPU, avoiding readbacks and leaving adjoining streets in front.
func extend_matte(tex:Texture2D,plan:Dictionary)->void:
	if not tex:return
	if not plan.has("camera_bounds") and not plan.get("indoor_light",false):return
	var bounds:Array=plan.get("camera_bounds",[0,0,extent.x*CELL,extent.y*CELL])
	var framing:Dictionary=plan.get("field_framing",{})
	var z:=float(framing.get("zoom",2.))
	for view in framing.get("views",[]):
		if view.size()>5:z=minf(z,float(view[5]))
	var size:=Vector2(extent*CELL)
	var center:=Vector2(bounds[0]+bounds[2],bounds[1]+bounds[3])*.5
	var margin:=Vector2(240,160)/z
	if center.x>=margin.x and size.x-center.x>=margin.x and center.y>=margin.y and size.y-center.y>=margin.y:
		return
	var matte:=Sprite2D.new()
	matte.texture=tex
	matte.region_enabled=true
	matte.region_rect=Rect2(0,0,1,1)
	matte.centered=false
	matte.position=Vector2(-256,-176)
	matte.scale=size-2.*matte.position
	matte.z_index=-20
	add_child(matte)

func setup(owner_world: Node2D,plan: Dictionary, overrides: Array = []) -> void:
	world = owner_world
	# The compressed layer and the sheet that decodes it belong together.
	if world.map_data.has("unova_native") or world.map_data.has("kalos_native"):
		base_sheet = 5
	elif world.map_data.has("platinum_native"):
		base_sheet = 4
	elif world.map_data.has("emerald_original"):
		base_sheet = 2
	else:
		base_sheet = 0
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	extent = Vector2i(plan.s[0],plan.s[1])
	ground_data = _unpack(plan.t)
	if plan.has("a"):
		above_data = _unpack(plan.a)
	for row in overrides:
		var offset := (int(row[1])*extent.x+int(row[0]))*2
		ground_data.encode_u16(offset,int(row[2]))
		if not above_data.is_empty(): above_data.encode_u16(offset,int(row[3]))
	ground = _layer()
	if plan.has("site_atlas"):
		# A facility can stream a dedicated sheet without expanding the
		# shared tileset or loading an entire 7,680 px image on mobile.
		var source := TileSetAtlasSource.new()
		source.texture = load(plan.site_atlas)
		source.texture_region_size = Vector2i(CELL,CELL)
		var tiles := TileSet.new()
		tiles.tile_size = Vector2i(CELL,CELL)
		tiles.add_source(source,0)
		site_columns = floori(source.texture.get_width()/float(CELL))
		for y in floori(source.texture.get_height()/float(CELL)):
			for x in site_columns:
				source.create_tile(Vector2i(x,y))
		ground.tile_set = tiles
	if plan.has("scene") and not plan.get("street_backdrop",false):
		var scene := Sprite2D.new()
		scene.centered = false
		scene.texture = load(plan.scene[0])
		scene.position = Vector2(plan.scene[1], plan.scene[2])
		if world.map_data.has("kalos_native"):
			scene.scale=Vector2(extent*CELL)/scene.texture.get_size()
		add_child(scene)
		if not plan.has("street_layer"):extend_matte(scene.texture,plan)
		if plan.has("overpass") and not plan.overpass.has("underlay"):
			var rect: Array = plan.overpass.deck
			bridge = Sprite2D.new()
			bridge.texture = scene.texture
			bridge.centered = false
			bridge.region_enabled = true
			bridge.region_rect = Rect2(rect[0],rect[1],rect[2],rect[3])
			bridge.position = scene.position + bridge.region_rect.position
			# The lower road can have its own paving. Older maps sample
			# another strip of the scene as the floor instead.
			vaulted_floor = bridge.duplicate()
			if plan.overpass.has("floor_texture"):
				vaulted_floor.texture = load(plan.overpass.floor_texture)
			var floor_origin: Array = plan.overpass.floor
			vaulted_floor.region_rect = Rect2(floor_origin[0], floor_origin[1], rect[2], rect[3])
			vaulted_floor.modulate = Color(0.58,0.64,0.75)
			vaulted_floor.visible = false
			add_child(vaulted_floor)
			if plan.overpass.has("deck_texture"):
				bridge.texture = load(plan.overpass.deck_texture)
				bridge.region_enabled = false
			bridge.z_index = 996
			bridge.visible = false
			bridge.material = ShaderMaterial.new()
			bridge.material.shader = preload("res://core/field_sight.gdshader")
			bridge.material.set_shader_parameter("arch",true)
			add_child(bridge)
	# Surveyed thresholds and obstacles stay on the original collision grid.
	# A sparse ground-only layer is cropped in logical 16 px map coordinates.
	var overlays: Array=[]
	if plan.has("street_layer"):overlays.append(plan.street_layer)
	overlays.append_array(plan.get("street_pages",[]))
	overlays.append_array(plan.get("berth_layers",[]))
	overlays.append_array(plan.get("snow_layers",[]))
	overlays.append_array(plan.get("autumn_layers",[]))
	if plan.has("siege_layer") and world.terrain_phase=="frozen":
		overlays.append(plan.siege_layer)
		modulate=Color(0.74,0.90,1.0)
	for layer in overlays:
		var streets := Sprite2D.new()
		streets.centered = false
		streets.texture = load(layer[0])
		streets.position = Vector2(layer[1],layer[2])
		if layer==plan.get("street_layer",[]) and streets.position==Vector2.ZERO:
			extend_matte(streets.texture,plan)
		# A shared field, or a scenic corner beyond it, replaces the
		# margin when the neighbouring road comes into view.
		if "-rim-" in str(layer[0]):streets.z_index=-2
		add_child(streets)
	if plan.has("rail_service"):
		var platform:=preload("res://core/field_train.gd").new()
		add_child(platform)
		platform.configure(plan.rail_service)
	if plan.has("cycleway"):
		var lane: Array=plan.cycleway
		cycleway=Sprite2D.new()
		cycleway.centered=false
		cycleway.texture=load(lane[0])
		cycleway.position=Vector2(lane[1],lane[2])
		cycleway.visible=world.taken.get("platinum_cycling_deck",false)
		add_child(cycleway)
	if plan.has("gym_floor"):
		preload("res://core/platinum_gym.gd").draw_floor(self,world,plan.gym_floor)
	if plan.get("overpass",{}).has("underlay"):
		# Reveal the whole open arch, preserving both end points and its
		# side walls. Other lanes, actors and their shadows remain visible.
		vaulted_floor=Sprite2D.new()
		vaulted_floor.texture=load(plan.overpass.underlay)
		vaulted_floor.centered=false
		vaulted_floor.region_enabled=true
		vaulted_floor.visible=false
		vaulted_floor.z_index=1
		vaulted_floor.modulate=Color(0.79,0.83,0.95)
		add_child(vaulted_floor)
	if world.map_data.has("platinum_atmosphere"):
		var wing:=preload("res://core/platinum_chateau.gd").new()
		wing.setup(world)
		add_child(wing)
	if world.map_data.has("platinum_lift"):
		var platform:=preload("res://core/platinum_lift.gd").new()
		platform.setup(world)
		add_child(platform)
	if plan.has("thermal_springs"):
		var vents:=preload("res://core/unova_volcano.gd").new()
		vents.name="ThermalSprings"
		vents.setup(plan.thermal_springs)
		add_child(vents)
	if plan.has("charge_shards"):
		var quartz:=preload("res://core/unova_charge.gd").new()
		quartz.name="ChargedSeam"
		quartz.setup(world,plan)
		add_child(quartz)
	if plan.has("rail_bays"):
		var trains:=preload("res://core/unova_rail.gd").new()
		add_child(trains)
		trains.setup(world,plan.rail_bays,plan.get("rail_columns",[]))
	if plan.has("highway"):
		var highway:=preload("res://core/unova_viaduct.gd").new()
		add_child(highway)
		highway.setup(world,plan.highway)
	if plan.has("compartments"):
		var rooms:=preload("res://core/field_compartments.gd").new()
		rooms.host=world
		rooms.views=plan.compartments
		rooms.name="Compartments"
		add_child(rooms)
	if plan.has("flight_shadows"):
		var shade:=preload("res://core/kalos_shadows.gd").new()
		shade.flights=plan.flight_shadows
		shade.name="FlightShadows"
		add_child(shade)
	if plan.has("flare_core"):
		var cell:=Vector2(plan.flare_core[0],plan.flare_core[1])
		var reactor:=preload("res://core/kalos_reactor.gd").new()
		reactor.world=world
		reactor.name="Reactor"
		reactor.position=cell*16+Vector2(8,15)
		reactor.z_index=99+int(cell.y)*2
		add_child(reactor)
	if plan.has("hour_fan"):
		var dial:=preload("res://core/kalos_sundial.gd").new()
		dial.position=Vector2(plan.hour_fan[0],plan.hour_fan[1])
		dial.name="Sundial"
		add_child(dial)
	if plan.has("unova_marks"):
		var marks:=preload("res://core/unova_marks.gd").new()
		marks.host=world
		marks.mode=plan.unova_marks
		marks.turbines=plan.get("turbines",[])
		marks.panels=world.map_data.get("unova_panels",{})
		marks.lots=world.map_data.get("avenue_lots",[])
		if plan.has("sail_row"):
			marks.z_index=100+2*int(plan.sail_row)
		marks.name="UnovaMarks"
		add_child(marks)
	if plan.has("funfair"):
		var fair:=preload("res://core/unova_funfair.gd").new()
		fair.host=world
		fair.mode=plan.funfair
		if plan.has("wheel_mount"):
			var mount:Array=plan.wheel_mount
			fair.scale=Vector2.ONE*float(mount[2])
			fair.position=Vector2(mount[0],mount[1])-fair.HUB*fair.scale
		fair.name="Fairground"
		add_child(fair)
	if plan.has("skyway"):
		var traffic:=preload("res://core/unova_skyway.gd").new()
		traffic.host=world
		add_child(traffic)
	if plan.has("tidal_lanes"):
		var eddies:=preload("res://core/unova_surface.gd").new()
		add_child(eddies)
		eddies.setup(world,plan.tidal_lanes)
	if plan.has("ocean_glass"):
		var shoals:=preload("res://core/unova_tunnel.gd").new()
		shoals.host=world
		add_child(shoals)
		var glass:=Sprite2D.new()
		glass.centered=false
		glass.texture=load(plan.ocean_glass)
		add_child(glass)
	if plan.has("steam_engine"):
		var engine:=preload("res://core/galar_steam.gd").new()
		engine.setup(world,plan.steam_engine)
		add_child(engine)
	if plan.has("city_grid"):
		var circuit:=preload("res://core/city_grid.gd").new()
		circuit.setup(world,plan.city_grid)
		add_child(circuit)
	if plan.has("ruin_lamps"):
		var floor_lights:=preload("res://core/ruin_relief.gd").new()
		floor_lights.world=world
		floor_lights.position=Vector2(plan.ruin_lamps[0],plan.ruin_lamps[1])*CELL
		add_child(floor_lights)
	if plan.has("league_lamps"):
		var lamps:=preload("res://core/unova_league.gd").new()
		lamps.progress=world.terrain_phase
		lamps.sockets=plan.league_lamps
		lamps.z_index=225
		add_child(lamps)
	if plan.has("rift"):
		var ghosts := preload("res://core/platinum_rift_scenery.gd").new()
		add_child(ghosts)
		ghosts.setup(world, plan.rift)
	if not above_data.is_empty():
		above = _layer()
		above.z_index = 997
	for key in plan.get("prop_cycles",{}):
		var frames:Array[Texture2D]=[]
		for path in plan.prop_cycles[key]:frames.append(load(path))
		if frames.size()>1:cycles[key]=frames
	for id in plan.get("shadow_models",[]):shadow_models[id]=true
	for prop in (plan.p+plan.get("street_props",[])):
		if plan.has("paddock") and prop[0]=="res://assets/kalos/maps/opening_rhyhorn.png":
			var pen:=preload("res://core/kalos_paddock.gd").new()
			pen.configure(plan.paddock)
			add_child(pen)
			continue
		var key := _chunk(Vector2i(prop[1],prop[2]))
		if not props_by_chunk.has(key):
			props_by_chunk[key] = []
		props_by_chunk[key].append(prop)
	_refresh()
	set_process(vaulted_floor != null or not foreground.is_empty() or not cycles.is_empty() or extent.x>CHUNK or extent.y>CHUNK)

func _unpack(content: String) -> PackedByteArray:
	return Marshalls.base64_to_raw(content).decompress(extent.x*extent.y*2,FileAccess.COMPRESSION_DEFLATE)

func _layer() -> TileMapLayer:
	var node := TileMapLayer.new()
	node.tile_set = _tileset()
	node.collision_enabled = false
	node.navigation_enabled = false
	node.occlusion_enabled = false
	add_child(node)
	return node

@warning_ignore("integer_division")
func _chunk(cell: Vector2i) -> Vector2i:
	return Vector2i(cell.x/CHUNK,cell.y/CHUNK)

func _process(delta: float) -> void:
	_refresh()
	if not cycles.is_empty():
		elapsed+=delta*8.0
		if elapsed>=1.0:
			phase+=floori(elapsed)
			elapsed-=floorf(elapsed)
			for prop in animated:
				var frames:Array=animated[prop]
				prop.texture=frames[phase%frames.size()]
	if not vaulted_floor and foreground.is_empty() and shielding.is_empty(): return
	var hero: Sprite2D = world._player_sprite
	if not is_instance_valid(hero): return
	var focus := hero.position + hero.offset + Vector2(0, 3)
	if bridge:
		bridge.visible = world.below_deck()
		vaulted_floor.visible = bridge.visible
		if bridge.visible: bridge.material.set_shader_parameter("actor", to_global(focus))
	elif vaulted_floor:
		var opening:Rect2i=world.open_arch()
		vaulted_floor.visible=opening.has_area()
		if vaulted_floor.visible:
			var deck:Array=world.overpass.deck
			var base:=Vector2i(int(deck[0]),int(deck[1]))
			vaulted_floor.position=opening.position
			vaulted_floor.region_rect=Rect2(opening.position-base,opening.size)
			# Reveal the channel over the last few pixels of the approach.
			# Keep the joists faintly visible through the shaded water.
			var foot:=Vector2(world.render_pos)*CELL+Vector2(8,8)
			var bounds:=Rect2(opening)
			var gap:=foot.distance_to(foot.clamp(bounds.position,bounds.end))
			vaulted_floor.modulate.a=0.85*(1.0-smoothstep(0.0,8.0,gap))
	_reveal(focus, hero.z_index)

func _reveal(focus: Vector2, actor_z: int) -> void:
	if focus == previous_focus: return
	previous_focus = focus
	var row := floori(focus.y / CELL)
	var near: Dictionary = foreground.get(row, {})
	var area := Rect2(focus-Vector2(12,16), Vector2(24,32))
	var applied := {}
	for prop in near:
		if prop.z_index <= actor_z or not area.intersects(near[prop]): continue
		if world.seat.offset==Vector2i.DOWN and prop.has_meta("backrest"):continue
		if not sight:
			sight = ShaderMaterial.new()
			sight.shader = preload("res://core/field_sight.gdshader")
		if not shielding.has(prop):
			if prop.material and prop.material==penumbra:
				if not overhang:overhang=penumbra.duplicate()
				prop.material=overhang
			else:prop.material=sight
		applied[prop] = true
	for prop in shielding:
		if not applied.has(prop): prop.material = penumbra if overhang and prop.material==overhang else null
	shielding = applied
	if not shielding.is_empty():
		sight.set_shader_parameter("actor", to_global(focus))
		if overhang:overhang.set_shader_parameter("actor", to_global(focus))

func _index_foreground(prop: Sprite2D, enable: bool) -> void:
	var bounds := Rect2(prop.position, prop.texture.get_size())
	if bounds.size.y <= CELL: return
	for row in range(floori(bounds.position.y / CELL)-1, ceili(bounds.end.y / CELL)+1):
		if enable:
			if not foreground.has(row): foreground[row] = {}
			foreground[row][prop] = bounds
		else:
			foreground[row].erase(prop)
			if foreground[row].is_empty(): foreground.erase(row)
	shielding.erase(prop)

func _refresh() -> void:
	# A telescope can point several streaming chunks away. Only the
	# field art follows that lens. Actors and collision stay in place.
	var center := _chunk(world.get_meta("lookout_cell",world.get("player_pos")))
	if center==current:
		return
	current = center
	previous_focus = Vector2.INF
	var wanted := {}
	var last := _chunk(extent-Vector2i.ONE)
	for y in range(maxi(center.y-1,0),mini(center.y+1,last.y)+1):
		for x in range(maxi(center.x-1,0),mini(center.x+1,last.x)+1):
			var key := Vector2i(x,y)
			wanted[key] = true
			if not active.has(key):
				_change(key,true)
	for key in active.keys():
		if not wanted.has(key):
			_change(key,false)

func _change(key: Vector2i,show_chunk: bool) -> void:
	var start := key*CHUNK
	var end := (start+Vector2i(CHUNK,CHUNK)).min(extent)
	for y in range(start.y,end.y):
		for x in range(start.x,end.x):
			var pos := Vector2i(x,y)
			var offset := (y*extent.x+x)*2
			if show_chunk:
				_set_tile(ground,pos,ground_data.decode_u16(offset))
				if above:
					_set_tile(above,pos,above_data.decode_u16(offset))
			else:
				ground.erase_cell(pos)
				if above:
					above.erase_cell(pos)
	if show_chunk:
		var objects := Node2D.new()
		add_child(objects)
		for p in props_by_chunk.get(key,[]):
			var sprite := Sprite2D.new()
			sprite.texture = load(p[0]) if str(p[0]).begins_with("res://") else prop_texture(p[0])
			if cycles.has(p[0]):
				var frames:Array=cycles[p[0]]
				sprite.texture=frames[phase%frames.size()]
				animated[sprite]=frames
			if shadow_models.has(p[0]):
				if not penumbra:
					penumbra=ShaderMaterial.new()
					penumbra.shader=preload("res://core/field_sight.gdshader")
					penumbra.set_shader_parameter("shadow_mask",true)
				sprite.material=penumbra
			sprite.centered = false
			var anchor: Array = p[3] if p.size() > 3 else _catalog.anchors[p[0]]
			sprite.position = Vector2(p[1]*CELL+8-anchor[0],(p[2]+1)*CELL-anchor[1])
			sprite.z_index = world.field_actor_layer(int(p[2]))-1
			if str(p[0]).ends_with("/bench_north.png"):sprite.set_meta("backrest",true)
			objects.add_child(sprite)
			if str(p[0]).ends_with("/clockface.png") and world.map_data.get("id","")=="alola_heahea":
				var hands=preload("res://core/island_clock.gd").new()
				hands.world=world
				sprite.add_child(hands)
			if str(p[0]).ends_with("/sealed/gate.png"):
				var tablets:=preload("res://core/ruin_relief.gd").new()
				tablets.world=world
				tablets.door=true
				sprite.add_child(tablets)
			_index_foreground(sprite, true)
		active[key] = objects
	else:
		for prop in active[key].get_children():
			animated.erase(prop)
			_index_foreground(prop, false)
		active[key].queue_free()
		active.erase(key)

func _set_tile(layer: TileMapLayer,pos: Vector2i,id: int) -> void:
	if site_columns>0 and layer==ground:
		layer.set_cell(pos,0,Vector2i(id%site_columns,floori(id/float(site_columns))))
	elif id==0:return
	elif base_sheet==2 and id>=49152:
		_paint(layer,pos,3,id-49152)
	elif base_sheet==0 and id>=32768:
		_paint(layer,pos,1,id-32768)
	else:
		_paint(layer,pos,base_sheet,id)
