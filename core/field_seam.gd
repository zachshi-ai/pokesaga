extends RefCounted
## A window over a neighbouring field, in the current map's coordinates.
## Only the active side owns a camera, player, collision, encounters and events.
const DIRECTIONS := [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
const HALF_SCREEN := Vector2(240,160)
const CELL := 16
const RETURN_WIDTH := 20 # cells, fieldcraft/corners.py
var view
var link: Array = []

func clear(w) -> void:
	if not is_instance_valid(view):return
	# The preview and its destination share named child nodes. Detach it
	# now so a same-frame interaction always resolves in the live field.
	view.queue_free()
	if view.get_parent()==w:w.remove_child(view)
	view=null
	link=[]
	w._apply_cam_limits()

# A drawn cap fills unused space outside a Sinnoh corner. A dictionary
# describes a surveyed Unova sector boundary inside either canvas.
static func _cap(r:Array)->int:
	return int(r[7][3]) if r.size()>7 and r[7] is Array else 0

func _open(w, row: Array) -> bool:
	if link==row and is_instance_valid(view):return true
	clear(w)
	var data=w.get_node_or_null("/root/Data")
	if data==null:return false
	var doc: Dictionary=data.load_map(w.map_data.region,row[0]).duplicate()
	if not doc.has("hoenn_art"):return false
	if doc.has("unova_native"):
		doc=preload("res://core/unova_seasons.gd").apply(doc,int(Time.get_date_dict_from_system().month))
		doc=preload("res://core/unova_ship.gd").active_map(doc,w.taken)
	if doc.get("platinum_flower","")=="closed" and w.taken.get("s_flower_path",false):
		doc=JSON.parse_string(FileAccess.get_file_as_string("res://content/platinum_native/flower/%s.json" % doc.id))
		preload("res://core/sinnoh_field.gd").populate(doc)
	link=row
	view=w.get_script().new()
	view.backdrop_only=true
	view.backdrop_row=int(row[3])
	view._npc_textures=w._npc_textures
	view._shadow_tex=w._shadow_tex
	view.map_data=doc
	view.taken=w.taken.duplicate(true)
	# The path adjoining the cycleway is at ground level. Its viaduct
	# can only be entered through the ticket halls.
	view.taken.platinum_cycling_deck=false
	view.tile_size=Vector2i(doc.size[0],doc.size[1])
	view.overpass=doc.hoenn_art.get("overpass",{})
	view.position=Vector2(link[2],link[3])*CELL
	_focus(w)
	w.add_child(view)
	view.set_process(false)
	if row.size()>7 and row[7] is Dictionary and row[7].behind:
		# Art in the unused quarter of the larger scene must remain
		# underneath the smaller scene in both directions of travel.
		w.move_child(view,0)
	if _cap(row)!=0:
		# Back the re-entrant corner. The exact same image and origin
		# are used on return. It cannot receive actions or add exits.
		var cap:Array=row[7]
		var backdrop:=Sprite2D.new()
		backdrop.texture=load(cap[0])
		backdrop.centered=false
		backdrop.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		backdrop.position=Vector2(cap[1],cap[2])*CELL-view.position
		backdrop.z_index=-1
		view.add_child(backdrop)
	var layer:=preload("res://core/emerald_field.gd").new()
	view.add_child(layer)
	var art:Dictionary=doc.hoenn_art.duplicate()
	# Painted margins for closed borders should never cover a crossing.
	art.street_pages=art.get("street_pages",[]).filter(func(r):
		return not str(r[0]).contains("-rim-") or "-rim-band-" in str(r[0]) or (int(row[1])%2==1 and "-rim-north" in str(r[0])))
	layer.setup(view,art)
	view.npcs=preload("res://core/frlg_actors.gd").roster(doc,view.taken)
	view.objects=doc.get("objects",[])
	view._draw_npcs()
	view._draw_objects()
	return true

func refresh(w,flags:Dictionary) -> void:
	if not is_instance_valid(view):return
	var active:Dictionary=flags.duplicate()
	active.platinum_cycling_deck=false
	if active==view.taken:return
	# The route itself changes when the flower path opens. Other
	# changes only affect the visible cast and one-shot pickups.
	var redock:bool=view.map_data.has("unova_berth") and preload("res://core/unova_ship.gd").dock(active)!=preload("res://core/unova_ship.gd").dock(view.taken)
	if redock or (view.map_data.has("platinum_flower") and active.get("s_flower_path",false)!=view.taken.get("s_flower_path",false)):
		clear(w)
		w._sync_player()
		return
	view.taken=active.duplicate(true)
	view.npcs=preload("res://core/frlg_actors.gd").roster(view.map_data,view.taken)
	view._draw_npcs()
	view._draw_objects()

func _focus(w) -> void:
	var local:=Vector2i(w.render_pos)-Vector2i(link[2],link[3])
	view.player_pos=local.clamp(Vector2i.ZERO,view.tile_size-Vector2i.ONE)
	view.render_pos=Vector2(view.player_pos)

func permits(w, dir:Vector2i) -> bool:
	var target:Dictionary=w.pending_warp
	if link.is_empty() or not target.get("connection",false):return false
	if target.map!=link[0] or dir!=DIRECTIONS[int(link[1])]:return false
	if Vector2i(target.at[0]+link[2],target.at[1]+link[3])!=w.player_pos+dir:return false
	# Animation only. The actual transfer still goes through every game
	# rule, even when this anticipatory step has been refused.
	var game=w.get_parent()
	if game and game.has_method("_party_can_move"):
		if target.get("sea_connection",false) and not game._party_can_move("SURF"):return false
		if w.map_data.has("platinum_native") and not load("res://core/sinnoh_side.gd").gate(game,target).is_empty():return false
	if w.map_data.has("unova_native"):
		return load("res://core/unova_campaign.gd").gate(target,w.taken,w.map_data).is_empty() and \
			load("res://core/unova_gyms.gd").gate(w.map_data,target,w.taken).is_empty() and \
			load("res://core/unova_ship.gd").gate(w.map_data,target,w.taken).is_empty()
	return load("res://core/sinnoh_campaign.gd").gate(target,w.taken,w.map_data).is_empty()

func frame(w, layout:Dictionary, point:Vector2, shift:float, local_zoom:float) -> bool:
	var pos:Vector2=w.render_pos
	var size:Vector2i=w.tile_size
	var gaps:=[pos.y,size.x-1.-pos.x,size.y-1.-pos.y,pos.x]
	var best:=1.
	var row:Array=[]
	for r in layout.neighbours:
		var side:=int(r[1])
		var along:=pos[side%2]
		var cross:float=gaps[side]
		if r.size()>7 and r[7] is Dictionary:
			# The rectangular canvas may extend beyond the actual edge
			# by one sector. Never peer through the back of that edge.
			cross=(float(r[7].line)-pos[1-side%2])*DIRECTIONS[side][1-side%2]
			if cross<-.01 and w.boundary_stride!=Vector2(DIRECTIONS[side]):continue
			cross=maxf(0.,cross)
		if cross>=12.:continue
		var cost:=cross/(12. if side%2 else 9.)
		if cost>best:continue
		# A nearby lane may end before the active field does. Keep the
		# player on the joint canvas, even when running along the border.
		var cap:int=_cap(r)
		if along<r[4]-.49 and cap>=0:continue
		if along>r[5]-.51 and cap<=0:continue
		var lateral:=INF
		for lane in r[6]:
			lateral=minf(lateral,maxf(float(lane[0])-along,along-float(lane[1])))
		cost=maxf(cost,lateral/6.)
		if cost>=1.:continue
		if cost<best or (cost==best and DIRECTIONS[side]==w.last_dir):
			row=r
			best=cost
	if row.is_empty() or not _open(w,row):
		clear(w)
		return false
	_focus(w)
	var axis:=int(row[1])%2
	var blend:=1.-smoothstep(0.09,1.,best)
	var z:=lerpf(local_zoom,2.,blend)
	var half:=HALF_SCREEN/z
	var bounds:=preload("res://core/hgss_field.gd").camera_bounds(w.map_data,size*CELL,Vector2i(half*2))
	var start:=Vector2(bounds.position)
	var end:=Vector2(bounds.end)
	var base:=(point+Vector2(0,shift)).clamp(start+half,end-half)
	# The two sides compute the same window even when a road enters
	# halfway along a town or several lanes share a shoreline.
	var target:=point
	var cap:int=_cap(row)
	var first:=float(row[4])-float(RETURN_WIDTH if cap<0 else 0)
	var last:=float(row[5])+float(RETURN_WIDTH if cap>0 else 0)
	var coast:Array=layout.get("edge_look",{}).get(row[0],[])
	if coast.size()==2:
		first-=float(coast[0])
		last+=float(coast[1])
	if row.size()>7 and row[7] is Dictionary:
		start[axis]=minf(start[axis],first*CELL)
		end[axis]=maxf(end[axis],last*CELL)
	if axis==1 and row[3]==0 and first==0. and start.y<0.:
		var other_bounds:Array=view.map_data.hoenn_art.get("camera_bounds",[])
		if other_bounds.size()==4:first=maxf(start.y,other_bounds[1])/CELL
	var lo:=first*CELL+half[axis]
	var hi:=last*CELL-half[axis]
	if cap<0:start[axis]=minf(start[axis],first*CELL)
	if cap>0:end[axis]=maxf(end[axis],last*CELL)
	target[axis]=clampf(point[axis],lo,hi)
	var center:=base.lerp(target,blend)
	var other:=1-axis
	if center[other]<half[other] or center[other]>size[other]*CELL-half[other]:
		center[axis]=clampf(center[axis],lo,hi)
	var offset:=Vector2(row[2],row[3])*CELL
	start[other]=minf(start[other],offset[other])
	end[other]=maxf(end[other],offset[other]+view.tile_size[other]*CELL)
	w.cam.limit_left=int(start.x)
	w.cam.limit_top=int(start.y)
	w.cam.limit_right=int(end.x)
	w.cam.limit_bottom=int(end.y)
	w.cam.zoom=Vector2.ONE*z
	w.cam.position=(center*z).round()/z
	return true
