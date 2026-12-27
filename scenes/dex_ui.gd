extends Control
## One number, several observed appearances. The search result, preview, detail
## card and full record sheet are all views of the same immutable notebook.
signal closed

const UI := preload("res://core/field_ui.gd")
const Catalog := preload("res://core/dex_catalog.gd")
const Art := preload("res://core/dex_art.gd")
const Effects := preload("res://core/dex_effect.gd")
const Notes := preload("res://core/dex_notebook.gd")
const SHINE_LABEL := Notes.COLORS
const REGIONS := Notes.REGIONS
const PER_PAGE := 6
const MARKS := {"star":"★","square":"◇","none":""}
const AMBER := Color("#985126")
var notebook
var seen:Array=[]
var caught:Array=[]
var ids:Array=[]
var entries:Dictionary={}
var matches:=[]
var page:=0
var pages:=1
var gen:=0
var status:=1
var query:=""
var grid:GridContainer
var search:LineEdit
var region_button:Button
var filter_button:Button
var prev_btn:Button
var next_btn:Button
var page_text:Button
var empty_label:Label
var reset_btn:Button
var detail:Control
var chooser:Control
var entry:=0
var options:Array=[]
var current:Dictionary={}
var shiny_kind:="none"
var tera:=""
var giant:=false
var rear:=false
var form_subcategory:=""
var detail_page:=""

func setup(p_seen:Array,p_caught:Array,p_records:Dictionary={})->void:
	UI.clear(self)
	detail=null
	chooser=null
	notebook=Notes.new(p_seen,p_caught,p_records)
	seen=notebook.known.keys()
	caught=notebook.owned.keys()
	entries=notebook.entries
	ids=Catalog.entry_ids()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var p:=UI.sheet(self)
	UI.header(p,"精灵图鉴","见过 %d  ·  已捕获 %d"%[seen.size(),caught.size()],handle_back,0)
	region_button=UI.button("",_choose_region)
	UI.place(p,region_button,8,53,87,36)
	filter_button=UI.button("",_choose_status)
	UI.place(p,filter_button,100,53,103,36)
	search=UI.search(p,"名称、编号或形态",208,53,264,36)
	search.text=query
	search.text_changed.connect(func(value:String):
		query=value.strip_edges()
		page=0
		_refresh())
	grid=GridContainer.new()
	grid.columns=3
	grid.add_theme_constant_override("h_separation",5)
	grid.add_theme_constant_override("v_separation",5)
	UI.place(p,grid,8,95,464,177)
	empty_label=UI.wrapped("",14,UI.MUTED)
	empty_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(p,empty_label,38,107,404,84)
	reset_btn=UI.button("",_reset_filters,true)
	UI.place(p,reset_btn,146,194,188,39)
	prev_btn=UI.button("‹  上一页",_turn.bind(-1))
	next_btn=UI.button("下一页  ›",_turn.bind(1))
	UI.place(p,prev_btn,8,278,108,36)
	UI.place(p,next_btn,364,278,108,36)
	page_text=UI.button("",_jump)
	page_text.accessibility_name="跳转页码"
	UI.place(p,page_text,122,278,236,36)
	_refresh()

func _grid_view(cols:int,top:int,gap:=6)->GridContainer:
	var sc:=UI.scroll(chooser,Vector2(8,top),Vector2(464,312-top))
	var g:=GridContainer.new()
	g.columns=cols
	g.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	g.add_theme_constant_override("h_separation",gap)
	g.add_theme_constant_override("v_separation",gap)
	sc.add_child(g)
	return g

func _option(g:GridContainer,value:String,act:Callable,selected:bool,high:int)->Button:
	var b:=UI.button(value,act,selected)
	b.custom_minimum_size=Vector2((445.-(g.columns-1)*6)/float(g.columns),high)
	b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	b.clip_text=true
	g.add_child(b)
	return b

func _choose_region()->void:
	_modal("选择地区","按世代和地区形态", "region")
	var g:=_grid_view(3,55)
	for i in REGIONS.size():
		var count:=0
		for id in ids:
			if notebook.include(id,query,status,i):count+=1
		var b:=_option(g,REGIONS[i],_region.bind(i),i==gen,56)
		_two_lines(b,REGIONS[i],"%d 条记录"%count,i==gen)

func _two_lines(b:Button,main:String,sub:String,selected:bool,left:=0)->void:
	b.accessibility_name=main+"　"+sub
	for key in ["font_color","font_hover_color","font_pressed_color","font_focus_color","font_hover_pressed_color"]:
		b.add_theme_color_override(key,Color.TRANSPARENT)
	var label:=UI.label(main,14,UI.CARD if selected else UI.INK)
	var small:=UI.label(sub,11,UI.PALE if selected else UI.MUTED)
	for line in [label,small]:
		line.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER if not left else HORIZONTAL_ALIGNMENT_LEFT
		line.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		line.anchor_right=1
		line.offset_right=-4
		line.offset_left=left+4
		b.add_child(line)
	label.offset_top=b.custom_minimum_size.y*.5-21
	label.offset_bottom=label.offset_top+23
	small.offset_top=label.offset_bottom
	small.offset_bottom=small.offset_top+19

func _region(i:int)->void:
	gen=i
	page=0
	handle_back()
	_refresh()

func _choose_status()->void:
	_modal("筛选图鉴",str(REGIONS[gen])+"　按已登记外观","status")
	var g:=_grid_view(4,55)
	for i in Notes.FILTERS.size():
		var count:=0
		for id in ids:
			if notebook.include(id,query,i,gen):count+=1
		var caption:String=Notes.FILTERS[i]
		var b:=_option(g,caption,_set_status.bind(i),i==status,58)
		_two_lines(b,caption,"%d 个编号"%count,i==status)

func _set_status(i:int)->void:
	status=i
	page=0
	handle_back()
	_refresh()

func _reset_filters()->void:
	gen=0
	status=0 if seen.is_empty() else 1
	query=""
	search.text=""
	page=0
	_refresh()

func _turn(delta:int)->void:
	page=clampi(page+delta,0,pages-1)
	_draw_page()

func _refresh()->void:
	region_button.text=REGIONS[gen]+"  ▾"
	filter_button.text=Notes.FILTERS[status]+"  ▾"
	matches.clear()
	for raw in ids:
		var id:=int(raw)
		if notebook.include(id,query,status,gen):matches.append(id)
	pages=maxi(1,ceili(float(matches.size())/PER_PAGE))
	page=clampi(page,0,pages-1)
	_draw_page()

func _draw_page()->void:
	UI.clear(grid)
	empty_label.visible=matches.is_empty()
	reset_btn.visible=matches.is_empty()
	if matches.is_empty():
		var fresh:bool=seen.is_empty() and query.is_empty() and status==1
		empty_label.text="还没有遇见过宝可梦。\n遭遇后，这里会记下它当时的样子。" if fresh else "当前筛选下没有匹配的记录。"
		reset_btn.text="查看全部编号" if seen.is_empty() else "清除筛选，查看已见"
	prev_btn.disabled=page==0
	next_btn.disabled=page+1>=pages
	page_text.disabled=pages==1
	page_text.text="%d / %d 页   ·   %d 条记录%s"%[page+1,pages,matches.size(),"  ▾" if pages>1 else ""]
	for k in range(page*PER_PAGE,mini((page+1)*PER_PAGE,matches.size())):
		_card(matches[k])

func _card(id:int)->void:
	var met:bool=notebook.known.has(id)
	var captured:bool=notebook.owned.has(id)
	var b:=UI.button("",_open_result.bind(id))
	b.custom_minimum_size=Vector2(151,86)
	grid.add_child(b)
	var title:String=notebook.caption(id)
	var row:Dictionary=notebook.first(id,query,status,gen)
	var description:="已捕获" if captured else ("已见" if met else "未发现")
	if not row.is_empty():
		var option:Dictionary=row.form
		var sample:Dictionary=row.sample
		var rank:String=MARKS[sample.shine]
		if int(option.species_id)!=id:title=Catalog.species_name(int(option.species_id))
		var art:=_mini(option,sample)
		UI.place(b,art,3,12,56,60)
		var total:int=notebook.albums[id].size()
		if total>1:
			var chip:=UI.label("×%d"%total,11,UI.GREEN)
			chip.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
			UI.place(b,chip,110,6,34,17)
		if not rank.is_empty():UI.place(b,UI.label(rank,13,AMBER),6,3,14,16)
	else:
		var hidden:=UI.label("?",27,UI.MUTED)
		hidden.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		UI.place(b,hidden,2,6,56,74)
	var key:="No.%04d"%id
	b.accessibility_name=key+" "+title+" "+description
	UI.place(b,UI.label(key,11,UI.MUTED),61,6,54,18)
	var nm:=UI.label(title,14,UI.INK if met else UI.MUTED)
	if title.length()>5:nm.add_theme_font_size_override("font_size",12)
	nm.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(b,nm,60,27,87,24)
	if met:UI.place(b,UI.label(("● " if captured else "")+description,11,UI.GREEN if captured else UI.MUTED),61,56,86,21)

func _mini(option:Dictionary,sample:Dictionary)->TextureRect:
	var image:=UI.art("")
	image.texture=Art.texture(int(option.species_id),str(option.art_key),sample.shine!="none")
	image.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	return image

func _jump()->void:
	_modal("跳到指定页","共 %d 页"%pages,"jump")
	var field:=UI.search(chooser,"输入页码",110,75,173,42)
	field.virtual_keyboard_type=LineEdit.KEYBOARD_TYPE_NUMBER
	field.max_length=4
	field.alignment=HORIZONTAL_ALIGNMENT_CENTER
	var go:=func():
		if not field.text.is_valid_int():return
		page=clampi(int(field.text)-1,0,pages-1)
		handle_back()
		_draw_page()
	UI.place(chooser,UI.button("前往",go,true),290,75,80,42)
	field.text_submitted.connect(func(_s):go.call())
	var g:=_grid_view(4,138)
	var step:=maxi(1,ceili(pages/12.))
	for i in range(1,pages+1,step):
		_option(g,"%d 页"%i,func():
			page=i-1
			handle_back()
			_draw_page(),i==page+1,50)

func _matches_record(id:int,text:String)->bool:
	return notebook.include(id,text,0)

func _open_result(id:int)->void:
	_show_detail(id,query)

func _show_detail(id:int,term:="")->void:
	entry=Catalog.entry_id(id)
	options=entries.get(entry,[])
	rear=false
	current={}
	if not options.is_empty():
		var row:Dictionary=notebook.first(entry,term if term!="" or entry==id else str(id),status,gen)
		if row.is_empty():row=notebook.albums[entry][0]
		current=row.form
		_set_state(row.sample)
	_draw_detail()

func _set_state(sample:Dictionary)->void:
	shiny_kind=sample.shine
	giant=sample.battle=="giant"
	tera="" if giant else str(sample.battle)

func _state()->String:
	return "giant" if giant else tera

func _sample()->Dictionary:
	for sample in current.observations:
		if sample.shine==shiny_kind and sample.battle==_state():return sample
	return current.observations[0]

func _draw_detail()->void:
	if is_instance_valid(detail):
		remove_child(detail)
		detail.queue_free()
	detail=UI.sheet(self)
	var known:=seen.has(entry)
	var label:String=notebook.caption(entry)
	var meta:="图鉴 No.%04d"%entry
	if not current.is_empty() and int(current.species_id)!=entry:
		label=Catalog.species_name(int(current.species_id))
		meta+="  ·  物种 %04d"%int(current.species_id)
	UI.header(detail,label,meta,handle_back,0)
	if not known or current.is_empty():
		UI.place(detail,UI.label("?",48,UI.MUTED),73,106,90,95)
		UI.place(detail,UI.wrapped("旧存档只记录了编号。再次遇见后，这里会收录当时的外观。" if known else "遇见后，这里会收录当时的外观。",16),158,102,290,96)
		return
	var side:=Panel.new()
	side.add_theme_stylebox_override("panel",UI.box(UI.PALE,UI.LINE,9))
	UI.place(detail,side,8,55,175,257)
	var pic:=UI.art("")
	pic.texture=Art.texture(int(current.species_id),str(current.art_key),shiny_kind!="none",rear)
	pic.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	var extent:=151 if giant or current.kind=="gmax" else 136
	UI.place(side,pic,(175-extent)/2.,25,extent,extent)
	var effect:=Effects.new()
	effect.shine=shiny_kind
	effect.tera=tera
	effect.giant=giant or current.kind=="gmax"
	UI.place(side,effect,4,0,167,172)
	var flip:=Button.new()
	flip.flat=true
	flip.accessibility_name="查看正面" if rear else "查看背面"
	flip.pressed.connect(_flip)
	flip.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	UI.place(side,flip,0,0,175,175)
	var scope:=UI.wrapped(str(current.label),14 if str(current.label).length()<=11 else 12,UI.INK)
	scope.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(side,scope,4,171,167,38)
	var state:String="已拥有" if _sample().rank==2 else "见过"
	UI.place(side,UI.label(state,13,UI.GREEN),13,211,67,36)
	var reverse:=UI.button("看正面" if rear else "看背面",_flip)
	UI.place(side,reverse,80,211,85,36)
	var info:=Catalog.stats(current)
	var x:=192
	for ty in info.get("types",[]):
		x+=_type(detail,ty,x)
	if tera!="":_type(detail,tera,x+3,"太晶 ")
	var size_text:="共 %d 种"%options.size()
	var hue_count:=0
	for key in SHINE_LABEL:
		if current.observations.any(func(s):return s.shine==key):hue_count+=1
	var states:={}
	for s in current.observations:states[s.battle]=true
	_detail_button(85,"形态",current.label,_pick_forms,size_text,options.size()>1)
	_detail_button(131,"闪光",SHINE_LABEL[shiny_kind],_pick_shine,"%d 种"%hue_count,hue_count>1)
	_detail_button(177,"战斗状态",Notes.battle(current,_state()),_pick_battle,"",states.size()>1)
	UI.place(detail,UI.button("查看种族值与特性   ›",_pick_stats),191,223,281,40)
	var records:int=notebook.albums[entry].size()
	UI.place(detail,UI.button("实遇记录    %d 种组合    ›"%records,_album,true),191,269,281,42)

func _detail_button(y:int,name_text:String,value:String,action:Callable,meta:="",interactive:=true)->void:
	var b:=UI.button("",action)
	if not interactive:
		b.disabled=true
		b.focus_mode=Control.FOCUS_NONE
		b.mouse_default_cursor_shape=Control.CURSOR_ARROW
		b.add_theme_stylebox_override("disabled",UI.box(UI.PAPER))
	b.accessibility_name=name_text+"　"+value+"　"+meta
	UI.place(detail,b,191,y,281,40)
	UI.place(b,UI.label(name_text,12,UI.MUTED),10,1,60,38)
	var words:=UI.label(value,14)
	words.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	if value.length()>11:words.add_theme_font_size_override("font_size",12)
	var hint:=meta if interactive and value.length()<9 else ""
	UI.place(b,words,73,1,187 if hint=="" else 130,38)
	if hint!="":
		var sub:=UI.label(meta,11,UI.GREEN)
		sub.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		UI.place(b,sub,204,1,55,38)
	if interactive:UI.place(b,UI.label("›",18,UI.GREEN),264,0,16,40)

func _type(parent:Control,ty:String,x:int,prefix:="")->int:
	var tint:=Color(str(Effects.TYPE_COLORS.get(ty,"75bb97")))
	var text:=prefix+Notes.element(ty)
	var width:=maxi(61,text.length()*14+20)
	var chip:=Panel.new()
	chip.mouse_filter=Control.MOUSE_FILTER_IGNORE
	chip.add_theme_stylebox_override("panel",UI.box(tint.lightened(.70),tint.lightened(.25),6))
	UI.place(parent,chip,x,54,width,25)
	var label:=UI.label(text,13)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(chip,label,0,0,width,25)
	return width+6

func _flip()->void:
	rear=not rear
	_draw_detail()

func _modal(title:String,hint:="",section:="")->void:
	if is_instance_valid(chooser):
		remove_child(chooser)
		chooser.queue_free()
	chooser=UI.sheet(self)
	detail_page=section
	if hint=="" and entry>0:
		hint="No.%04d  %s"%[entry,notebook.caption(entry)]
	UI.header(chooser,title,hint,handle_back)

func _preview(g:GridContainer,option:Dictionary,sample:Dictionary,title:String,sub:String,fn:Callable,active:bool,large:=false)->void:
	var b:=_option(g,title,fn,active,122 if large else 59)
	if not large:
		_two_lines(b,title,sub,active,53)
		UI.place(b,_mini(option,sample),3,4,50,50)
		return
	b.accessibility_name=title+"　"+sub
	b.text=""
	var name_tag:=UI.label(title,14,UI.CARD if active else UI.INK)
	var description:=UI.label(sub,11,UI.PALE if active else UI.MUTED)
	for tag in [name_tag,description]:
		tag.anchor_right=1
		tag.offset_left=5
		tag.offset_right=-5
		tag.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		tag.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		b.add_child(tag)
	name_tag.offset_top=76
	name_tag.offset_bottom=98
	description.offset_top=97
	description.offset_bottom=116
	var image:=_mini(option,sample)
	b.add_child(image)
	image.set_anchors_and_offsets_preset(PRESET_CENTER_TOP)
	image.offset_left=-34
	image.offset_top=7
	image.size=Vector2(68,68)
	var effect:=Effects.new()
	effect.shine=sample.shine
	effect.giant=sample.battle=="giant" or option.kind=="gmax"
	if sample.battle!="giant":effect.tera=sample.battle
	b.add_child(effect)
	effect.set_anchors_and_offsets_preset(PRESET_CENTER_TOP)
	effect.offset_left=-48
	effect.offset_top=3
	effect.size=Vector2(96,74)
	# Keep the text as the button's public name for keyboard navigation.
	b.text=title
	for state in ["font_color","font_focus_color","font_pressed_color","font_hover_color","font_hover_pressed_color"]:
		b.add_theme_color_override(state,Color.TRANSPARENT)

func _pick_forms()->void:
	_form_list("")

func _best(option:Dictionary)->Dictionary:
	var best:Dictionary=option.observations[0]
	for sample in option.observations:
		if sample.shine==shiny_kind:
			best=sample
			if sample.battle==_state():return best
	return best

func _form_list(category:String)->void:
	_modal("选择形态","共 %d 种"%options.size(),"forms")
	form_subcategory=category
	var many:=options.size()>8
	var cats:={}
	for option in options:
		var key:=Catalog.category(option)
		cats[key]=int(cats.get(key,0))+1
	var tabs:bool=many and cats.size()>1 and cats.size()<=4
	var g:=_grid_view(2,136 if tabs else (96 if many else 54))
	var fill:=func(q:String)->void:
		UI.clear(g)
		g.get_parent().scroll_vertical=0
		for option in options:
			if not form_subcategory.is_empty() and Catalog.category(option)!=form_subcategory:continue
			if not q.is_empty() and not Notes.normalized(str(option.label)+str(option.art_key)+str(option.slug)+Catalog.category(option)).contains(Notes.normalized(q)):continue
			var text:="%s  ·  %d 条记录"%[Catalog.category(option),option.observations.size()]
			_preview(g,option,_best(option),option.label,text,_select_form.bind(option),current.key==option.key,options.size()<=4)
		if not g.get_child_count():g.add_child(UI.label("没有匹配的形态",14,UI.MUTED))
	if many:
		var input:=UI.search(chooser,"搜索已登记的形态",8,52,464,37)
		input.text_changed.connect(fill)
		if tabs:
			var group:=HBoxContainer.new()
			UI.place(chooser,group,8,94,464,36)
			var titles:=[""]+cats.keys()
			for cat in titles:
				var b:=UI.button("全部" if cat=="" else str(cat),func():
					form_subcategory=cat
					for index in titles.size():
						UI.style_button(group.get_child(index),titles[index]==cat)
					fill.call(input.text),cat==category)
				b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
				b.clip_text=true
				group.add_child(b)
	fill.call("")

func _select_form(option:Dictionary)->void:
	if option not in options:return
	var best:=_best(option)
	current=option
	_set_state(best)
	_finish_pick()

func _pick_shine()->void:
	_modal("选择闪光","当前形态 · 已登记","shine")
	var g:=_grid_view(2,53)
	for key in SHINE_LABEL:
		var matching:Array=current.observations.filter(func(s):return s.shine==key)
		if matching.is_empty():continue
		var found:Dictionary=matching.front()
		for sample in matching:
			if sample.battle==_state():found=sample
		var line:String=Notes.battle(current,found.battle)
		if matching.size()>1:line+=" 等 %d 种"%matching.size()
		_preview(g,current,found,SHINE_LABEL[key],line,_select_shine.bind(key),key==shiny_kind,true)
	_more(g)

func _more(g:GridContainer)->void:
	var note:=UI.button("查看所有实遇组合  ›",_album)
	note.custom_minimum_size.y=59
	note.size_flags_horizontal=SIZE_EXPAND_FILL
	g.add_child(note)

func _select_shine(key:String)->void:
	var matching:Array=current.observations.filter(func(sample):return sample.shine==key)
	if matching.is_empty():return
	var next:Dictionary=matching[0]
	for sample in matching:
		if sample.battle==_state():next=sample;break
	_set_state(next)
	_finish_pick()

func _pick_battle()->void:
	_modal("选择战斗状态",SHINE_LABEL[shiny_kind]+" · 已登记","battle")
	var g:=_grid_view(2,54)
	var actual:={}
	for s in current.observations:
		if s.shine==shiny_kind or not actual.has(s.battle):actual[s.battle]=s
	for s in actual.values():
		var title:=Notes.battle(current,s.battle)
		var state:="已拥有" if int(s.rank)==2 else "已见"
		if s.shine!=shiny_kind:title=SHINE_LABEL[s.shine]+" · "+title
		var hint:=str(SHINE_LABEL[s.shine])+" · "+state if s.shine==shiny_kind else "同时切换闪光 · "+state
		_preview(g,current,s,title,hint,_pick_pair.bind(s),s.battle==_state(),actual.size()<=4)
	_more(g)

func _pick_pair(sample:Dictionary)->void:
	if sample not in current.observations:return
	_set_state(sample)
	_finish_pick()

func _select_battle(value:String)->void:
	for sample in current.observations:
		if sample.shine==shiny_kind and sample.battle==value:
			_set_state(sample)
			_finish_pick()
			return

func _album()->void:
	var album:Array=notebook.albums[entry]
	_modal("实遇记录","No.%04d   ·   %d 种组合"%[entry,album.size()],"album")
	var has_filter:=album.size()>8
	var g:=_grid_view(2,97 if has_filter else 55)
	var fill:=func(q:String):
		UI.clear(g)
		g.get_parent().scroll_vertical=0
		var needle:=Notes.normalized(q)
		for row in album:
			if needle!="" and not str(row.tags).contains(needle) and not Catalog.matches_variant(row.form,needle):continue
			var s:Dictionary=row.sample
			var active:bool=row.form.key==current.key and s.shine==shiny_kind and s.battle==_state()
			var label:="%s · %s · %s"%[SHINE_LABEL[s.shine],row.caption,"拥有" if s.rank==2 else "见过"]
			_preview(g,row.form,s,row.form.label,label,_select_record.bind(row),active,album.size()<=4)
		if not g.get_child_count():g.add_child(UI.label("  没有这样的遭遇记录",13,UI.MUTED))
	if has_filter:
		var input:=UI.search(chooser,"按花纹、颜色、闪光或战斗状态查找",8,52,464,38)
		input.text_changed.connect(fill)
	fill.call("")

func _select_record(row:Dictionary)->void:
	if row not in notebook.albums[entry]:return
	current=row.form
	_set_state(row.sample)
	_finish_pick()

func _pick_stats()->void:
	_modal("种族值与特性","","stats")
	var info:=Catalog.stats(current)
	var base:Dictionary=info.get("base",{})
	var left:=Panel.new()
	left.add_theme_stylebox_override("panel",UI.box(UI.CARD))
	UI.place(chooser,left,8,54,223,257)
	var scope:=UI.label(str(current.label),15,UI.GREEN)
	scope.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(left,scope,11,5,202,30)
	var total:=0
	var labels:=["HP","攻击","防御","特攻","特防","速度"]
	var fills:=["#479466","#dd8955","#d5ab4d","#677fbd","#478d99","#ac76a4"]
	var stats:=["hp","atk","def","spa","spd","spe"]
	for i in stats.size():
		var v:=int(base.get(stats[i],0))
		total+=v
		var y:=39+29*i
		UI.place(left,UI.label(labels[i],13),12,y,36,24)
		UI.place(left,UI.label(str(v),14),51,y,38,24)
		var track:=ColorRect.new()
		track.color=UI.PALE
		UI.place(left,track,88,y+7,121,10)
		var value:=ColorRect.new()
		value.color=Color(fills[i])
		UI.place(track,value,0,0,clampi(roundi(v*121./200.),1,121),10)
	UI.place(left,UI.label("合计   %d"%total,15,UI.GREEN),12,214,110,34)
	UI.place(left,UI.label("捕获率 %d"%int(info.get("catch_rate",0)),12,UI.MUTED),124,214,97,34)
	var rows:=UI.list_box(UI.scroll(chooser,Vector2(240,55),Vector2(232,256)),5)
	for ref in info.get("abilities",[]):
		var ability_name:=str(Data.abilities.get(int(ref),{}).get("name",""))
		if ability_name=="":continue
		rows.add_child(UI.label(ability_name,15,UI.GREEN))
		var desc:=str(Data.ability_effect(ability_name).get("desc",""))
		if desc!="":rows.add_child(UI.wrapped(desc,13))
	if current.has("height_dm") and current.has("weight_hg"):
		rows.add_child(UI.wrapped("身高 %.1f 米　体重 %.1f 千克"%[float(current.height_dm)/10.,float(current.weight_hg)/10.],13,UI.MUTED))

func _finish_pick()->void:
	form_subcategory=""
	handle_back()
	_draw_detail()

func handle_back()->bool:
	form_subcategory=""
	if is_instance_valid(chooser):
		remove_child(chooser)
		chooser.queue_free()
		chooser=null
		detail_page=""
	elif is_instance_valid(detail):
		remove_child(detail)
		detail.queue_free()
		detail=null
		entry=0
	else:
		closed.emit()
		queue_free()
	return true
