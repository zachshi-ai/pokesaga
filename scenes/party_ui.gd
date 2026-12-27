extends Control

const UI := preload("res://core/field_ui.gd")
const Party := preload("res://core/party.gd")
const Growth := preload("res://core/growth.gd")

signal closed
signal reordered
signal evolve_with(slot: int, item_name: String)
signal tera_change(slot: int, tera_type: String)
signal held_change(slot: int, held_key: String, item_name: String)

var party: Array = []
var bag: Array = []
var region: String = ""
var detail: Control
var list: Control
var chooser: Control
var selected:=-1
var tab:=0
var arranging:=false
var source:=-1
var confirming:=""
var picker_scroll:ScrollContainer
var picker_rows:VBoxContainer
var picker_query:LineEdit
const Cards:=preload("res://core/member_cards.gd")
const TABS:=["概况","招式","成长"]
const ACTIONS:={"held":"选择携带物品","tera":"使用太晶碎块","evo":"选择进化道具"}

func setup(p_party:Array,p_bag:Array=[],p_region:String="")->void:
	party=p_party
	bag=p_bag
	region=p_region
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build()

func _build(resume:=-1)->void:
	UI.clear(self)
	detail=null
	chooser=null
	selected=-1
	tab=0
	var base:=UI.sheet(self)
	var count:=Party.occupied(party)
	var title:="同行队伍  %d / 12"%count
	if arranging:title="选择第一只" if source<0 else "与 %02d 调换"%(source+1)
	UI.header(base,title,"",handle_back,1)
	var swap:=UI.button("取消调换" if arranging else "调换位置",_arrange,arranging)
	swap.disabled=count<2
	UI.place(base,swap,351,4,120,36)
	list=Cards.grid(base,Vector2(8,54),Vector2(464,258))
	if not count:
		UI.center(base,"还没有同行的伙伴",17,UI.INK,24,110,432,38)
		UI.center(base,"在本地区领取初始伙伴，或从电脑里取回队员。",13,UI.MUTED,24,155,432,33)
		return
	for i in Party.MAX_SIZE:
		var m:Dictionary=party[i] if i<party.size() and party[i] is Dictionary else {}
		var mark:="已选" if source==i else ("首发" if i==0 and Cards.condition(m)=="" else "")
		var b:=Cards.slot(list,m,i,_select.bind(i),mark,61,source==i)
		if i==resume and not b.disabled:b.grab_focus.call_deferred()

func _arrange()->void:
	arranging=not arranging
	source=-1
	_build()

func _select(i:int)->void:
	if not arranging:
		_open_detail(i)
	elif source<0 or source==i:
		source=i if source<0 else -1
		_build(i)
	else:
		_exchange(source,i)

func _exchange(a:int,b:int)->void:
	var old=party[a]
	party[a]=party[b]
	party[b]=old
	arranging=false
	source=-1
	_build(b)
	reordered.emit()

func _open_detail(i:int)->void:
	if i<0 or i>=party.size() or not party[i] is Dictionary or party[i].is_empty():return
	if is_instance_valid(detail):
		remove_child(detail)
		detail.queue_free()
	selected=i
	var m:Dictionary=party[i]
	detail=UI.sheet(self)
	var sex:=Growth.evolution_sex(m)
	var symbol:=" ♀" if sex=="female" else (" ♂" if sex=="male" else "")
	var label:=str(Data.form_of(int(m.species_id),str(m.get("form",""))).get("label",""))
	var title:=Cards.title(m).trim_suffix("（"+label+"）") if label!="" else Cards.title(m)
	UI.header(detail,title+symbol,label if label!="" else "队员 %02d  /  %02d"%[i+1,Party.occupied(party)],handle_back)
	var side:=Panel.new()
	side.add_theme_stylebox_override("panel",UI.box(UI.PALE))
	UI.place(detail,side,8,54,142,258)
	UI.place(side,UI.member_portrait(m),8,32,126,116)
	var id:=int(m.get("species_id",0))
	UI.center(side,"No.%03d   Lv.%d"%[id,int(m.get("level",1))],13,UI.INK,2,145,138,22)
	if Party.occupied(party)>1:
		for delta in [-1,1]:
			var arrow:=UI.button("‹" if delta<0 else "›",_browse.bind(delta))
			arrow.accessibility_name="上一只" if delta<0 else "下一只"
			UI.place(side,arrow,4 if delta<0 else 97,4,41,36)
	UI.center(side,"%02d"%(i+1),15,UI.GREEN,46,4,50,36)
	UI.center(side,"HP   "+Cards.life(m),13,UI.INK if int(m.hp)>0 else Cards.ALERT,4,169,134,21)
	UI.meter(side,10,195,122,float(m.get("hp",0))/maxi(1,int(m.get("max_hp",1))))
	var first:=UI.button("首发队员" if i==0 else "设为首发",_exchange.bind(i,0),true)
	first.disabled=i==0
	UI.place(side,first,8,212,126,38)
	for k in TABS.size():
		var btn:=UI.button(TABS[k],_page.bind(k),k==tab)
		UI.place(detail,btn,158+k*106,54,102,36)
	match tab:
		0:_summary(m)
		1:_moves(m)
		2:_growth(m)
	var held:=Data.item_name(str(m.held)) if str(m.get("held",""))!="" else Data.berry_name(str(m.get("berry","")))
	var use_item:=UI.button("携带物品 · "+(held if held!="" else "无"),_choose.bind("held"))
	UI.place(detail,use_item,158,230,314,39)
	var evolve:=not Growth.item_evolutions(m,region).is_empty()
	var tera:=Data.type_name(str(m.get("tera_type","normal")))
	UI.place(detail,UI.button("太晶属性 · "+tera,_choose.bind("tera")),158,273,186 if evolve else 314,39)
	if evolve:UI.place(detail,UI.button("道具进化",_choose.bind("evo")),349,273,123,39)

func _page(which:int)->void:
	tab=which
	_open_detail(selected)

func _browse(delta:int)->void:
	for step in range(1,party.size()+1):
		var i:=posmod(selected+step*delta,party.size())
		if party[i] is Dictionary and not party[i].is_empty():
			_open_detail(i)
			return

func _summary(m:Dictionary)->void:
	var types:PackedStringArray=[]
	for key in m.get("types",[]):types.append(Data.type_name(str(key)))
	var state:=Cards.condition(m)
	var species:=Data.species_of(int(m.get("species_id",0)))
	var growth:=str(species.get("growth","medium_fast"))
	var level:=int(m.get("level",1))
	var xp:=int(m.get("exp",Growth.exp_for_level(level,growth)))
	var heading:="  ·  ".join([" / ".join(types),str(m.get("nature","坦率"))+"性格"])
	UI.place(detail,UI.label(heading,13),164,92,185,23)
	if state!="":UI.center(detail,state,13,Cards.ALERT,380,92,80,23)
	var ability:=str(m.get("ability_name",""))
	var fn:=UI.button("特性 · "+(ability if ability else "无"),_show_ability)
	fn.disabled=ability==""
	UI.place(detail,fn,158,117,148,37)
	var xp_next:=maxi(0,Growth.exp_for_level(level+1,growth)-xp)
	UI.center(detail,"已满级" if level>=Growth.MAX_LEVEL else "还差 %d 经验升级"%xp_next,12,UI.MUTED,309,117,164,25)
	UI.meter(detail,322,145,138,1.0 if level>=Growth.MAX_LEVEL else Growth.progress(xp,level,growth))
	var keys:=Party.STAT_LABELS.keys()
	for k in keys.size():
		var stat:String=keys[k]
		var value:=int(m.get("max_hp",0)) if stat=="hp" else int(m.get("stats",{}).get(stat,0))
		var x:=164+(k%3)*105
		var y:=161+floori(k/3.0)*31
		UI.place(detail,UI.label(Party.STAT_LABELS[stat],12,UI.MUTED),x,y,42,26)
		UI.place(detail,UI.label(str(value),15),x+39,y,53,26)

func _show_ability()->void:
	var m:Dictionary=party[selected]
	var info:Dictionary=Data.abilities.get(int(m.get("ability",-1)),{})
	chooser=UI.sheet(self)
	UI.header(chooser,str(m.get("ability_name","")),"特性  ·  "+str(m.name),handle_back)
	var rows:=UI.list_box(UI.scroll(chooser,Vector2(24,67),Vector2(432,234)))
	rows.add_child(UI.wrapped(str(info.get("desc","暂无说明。")),16))

func _moves(m:Dictionary)->void:
	var pp:Array=m.get("pp",[])
	for k in mini(4,m.get("moves",[]).size()):
		var id:=int(m.moves[k])
		var move:=Data.move_of(id)
		var name_label:=str(move.get("name","招式"))
		var btn:=UI.button("",_show_move.bind(k))
		btn.accessibility_name=name_label
		btn.add_theme_stylebox_override("pressed",UI.box(UI.PALE,UI.GREEN))
		UI.place(detail,btn,158+(k%2)*159,96+floori(k/2.0)*66,155,62)
		UI.center(btn,name_label,14,UI.INK,3,3,149,27)
		var max_pp:=int(move.get("pp",0))+int(m.get("pp_bonus",{}).get(str(id),0))
		var left:=int(pp[k]) if k<pp.size() else max_pp
		var line:="%s     PP %d / %d"%[Data.type_name(str(move.get("type","normal"))),left,max_pp]
		UI.center(btn,line,12,Cards.ALERT if left==0 else UI.MUTED,3,30,149,26)
	if m.get("moves",[]).is_empty():UI.center(detail,"还没有学会招式",14,UI.MUTED,158,140,314,42)

func _show_move(k:int)->void:
	var m:Dictionary=party[selected]
	var move:=Data.move_of(int(m.moves[k]))
	chooser=UI.sheet(self)
	UI.header(chooser,str(move.get("name","")),"招式 %d  ·  %s"%[k+1,m.name],handle_back)
	var category:=str({"physical":"物理","special":"特殊","status":"变化"}.get(str(move.get("category","")),"变化"))
	var power:=int(move.get("power",0))
	var accuracy:=int(move.get("accuracy",0))
	var row:=[Data.type_name(str(move.get("type","normal")))+"属性",category,"威力  "+(str(power) if power else "—"),"命中  "+("%d%%"%accuracy if accuracy else "—")]
	for j in row.size():UI.center(chooser,row[j],15,UI.GREEN,8+j*116,59,116,42)
	var rows:=UI.list_box(UI.scroll(chooser,Vector2(22,107),Vector2(436,144)))
	rows.add_child(UI.wrapped(str(move.get("desc","暂无说明。")),15))
	var btn:=UI.button("与第一个招式调换" if k else "已是第一个招式",_move_first.bind(k),true)
	btn.disabled=k==0
	UI.place(chooser,btn,24,265,432,42)

func _move_first(k:int)->void:
	var m:Dictionary=party[selected]
	if not m.get("pp") is Array:m.pp=[]
	while m.pp.size()<m.moves.size():
		var id:=int(m.moves[m.pp.size()])
		m.pp.append(int(Data.move_of(id).get("pp",0))+int(m.get("pp_bonus",{}).get(str(id),0)))
	for a in [m.moves,m.pp]:
		var first=a[0]
		a[0]=a[k]
		a[k]=first
	handle_back()
	_open_detail(selected)
	reordered.emit()

func _growth(m:Dictionary)->void:
	var sc:=UI.scroll(detail,Vector2(158,96),Vector2(314,129))
	var rows:=UI.list_box(sc,3)
	var line:=UI.label("经验  %d     亲密度  %d"%[int(m.get("exp",0)),int(m.get("friendship",0))],13,UI.GREEN)
	line.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	rows.add_child(line)
	var table:=GridContainer.new()
	table.add_theme_constant_override("h_separation",2)
	table.add_theme_constant_override("v_separation",2)
	table.columns=7
	rows.add_child(table)
	for key in ["","effort","ivs"]:
		for stat in [""]+Party.STAT_LABELS.keys():
			var caption:=""
			if stat=="":caption=str({"effort":"努力","ivs":"个体"}.get(key,""))
			elif key=="":caption=Party.STAT_LABELS[stat]
			elif key=="effort":caption=str(int(m.get(key,{}).get(stat,0)))
			else:caption=str(Party.effective_iv(m,stat))+("↑" if m.get("hyper_trained",{}).get(stat,false) else "")
			var cell:=UI.label(caption,12,UI.MUTED if stat=="" or key=="" else UI.INK)
			cell.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			cell.custom_minimum_size=Vector2(40,20)
			table.add_child(cell)
	var awards: Array=[]
	if m.get("effort_ribbon",false):awards.append("努力奖章")
	if m.get("artist_ribbon",false):awards.append("美术奖章")
	var contest=preload("res://core/emerald_contest.gd")
	for category in m.get("contest_ribbons",{}):
		var rank:=int(m.contest_ribbons[category])
		if rank>0 and int(category)>=0 and int(category)<contest.CATEGORIES.size():
			awards.append(str(contest.CATEGORIES[int(category)])+"·"+str(contest.RANKS[mini(rank-1,contest.RANKS.size()-1)])+"奖章")
	var sinnoh=preload("res://core/sinnoh_contests.gd")
	for cat in m.get("sinnoh_ribbons",{}):
		var earned := clampi(int(m.sinnoh_ribbons[cat]),0,4)
		if int(cat)>=0 and int(cat)<5:
			for rank_id in earned:awards.append("神奥"+str(sinnoh.CATS[int(cat)])+"·"+str(sinnoh.RANKS[rank_id])+"奖章")
	if not awards.is_empty():rows.add_child(UI.wrapped("奖章　"+"　".join(awards)))
	if awards.is_empty():rows.add_child(UI.wrapped("尚未获得奖章",12,UI.MUTED))
	if not m.get("hyper_trained",{}).is_empty():rows.add_child(UI.wrapped("↑ 表示极限特训后的个体值。",12,UI.GREEN))

func _choose(kind:String)->void:
	chooser=UI.sheet(self)
	chooser.name="Items"
	UI.header(chooser,ACTIONS[kind],str(party[selected].name),handle_back)
	picker_rows=null
	picker_query=null
	var top:=54
	var held:=kind=="held"
	var has_item:=held and (str(party[selected].get("held",""))!="" or str(party[selected].get("berry",""))!="")
	if held:
		picker_query=UI.search(chooser,"搜索携带物品或树果",9,54,281 if has_item else 462)
		picker_query.text_changed.connect(func(q):_list_items(kind,q))
		if has_item:UI.place(chooser,UI.button("取下当前携带物品",_apply.bind("held","","")),296,54,175,38)
		top=99
	picker_scroll=UI.scroll(chooser,Vector2(9,top),Vector2(462,313-top))
	picker_rows=UI.list_box(picker_scroll)
	_list_items(kind,"")

func _list_items(kind:String,q:String)->void:
	UI.clear(picker_rows)
	picker_scroll.scroll_vertical=0
	var allowed:PackedStringArray=[]
	for obj in bag:
		if not obj is Dictionary or int(obj.get("count",0))<1:continue
		var cat:=str(obj.get("category",""))
		var item_name:=str(obj.get("name",""))
		if q.strip_edges()!="" and not item_name.containsn(q.strip_edges()):continue
		var key:=""
		if kind=="held" and cat in ["held","berry"]:
			key="berry:"+str(obj.get("berry","")) if cat=="berry" else str(obj.get("held",""))
		elif kind=="tera" and cat=="tera":
			key=str(obj.get("tera",""))
		elif kind=="evo":
			var evo:=Growth.evolution_for_item(party[selected],Data.bag_evo_key(obj),region)
			if not evo.is_empty():
				key=str(evo.to)
				allowed.append(str(evo.item))
		if key.is_empty():continue
		var title:="%s    ×%d"%[item_name,int(obj.count)]
		var btn:=UI.button(title,_confirm.bind(kind,key,item_name) if kind in ["evo","tera"] else _apply.bind(kind,key,item_name))
		btn.custom_minimum_size.y=42
		if kind=="tera" and key==str(party[selected].get("tera_type","")):
			btn.disabled=true
			btn.text+="  ·  当前属性"
		picker_rows.add_child(btn)
	if kind=="evo":
		for rule in Growth.item_evolutions(party[selected],region):
			if rule.item in allowed:continue
			var next:=Data.stats_of(int(rule.to),str(rule.get("form","")))
			picker_rows.add_child(UI.wrapped("需要%s　→　%s"%[Data.evo_item_name(rule.item),next.get("name","")],14,UI.MUTED))
	elif picker_rows.get_child_count()==0:
		var hint:="没有匹配的物品。"
		if q.strip_edges()=="":hint="还没有可携带的道具或树果。" if kind=="held" else "在背包中备好对应属性的太晶碎块后，就能在这里更改属性。"
		picker_rows.add_child(UI.wrapped(hint,14,UI.MUTED))

func _confirm(kind:String,key:String,title:String)->void:
	confirming=kind
	chooser.hide()
	var choice:=UI.sheet(self)
	choice.name="Use"
	UI.header(choice,"确认使用",str(party[selected].name),handle_back)
	var desc:="改为%s属性"%Data.type_name(key)
	if kind=="evo":
		var evo:=Growth.evolution_for_item(party[selected],Data.evo_item_key(title),region)
		var next:=Data.stats_of(int(key),str(evo.get("form","")))
		desc="进化为%s"%str(next.get("name",""))
	UI.place(choice,UI.wrapped("消耗 1 个%s，让%s%s。"%[title,party[selected].name,desc],16),24,73,432,109)
	UI.place(choice,UI.button("取消",handle_back),24,205,205,42)
	UI.place(choice,UI.button("确认使用",_apply.bind(kind,key,title),true),238,205,218,42)
	chooser=choice

func _apply(kind: String, key: String, title: String) -> void:
	var i := selected
	if confirming!="":handle_back()
	handle_back()
	if kind=="held": held_change.emit(i,key,title)
	elif kind=="tera": tera_change.emit(i,key)
	else: evolve_with.emit(i,title)

func refresh() -> void:
	if is_queued_for_deletion(): return
	if selected>=0:_open_detail(selected)
	else:_build()

func handle_back() -> bool:
	if is_instance_valid(chooser):
		remove_child(chooser)
		chooser.queue_free()
		chooser = null
		if confirming!="":
			chooser=get_node("Items")
			chooser.show()
			confirming=""
	elif is_instance_valid(detail):
		_build(selected)
	elif arranging:
		_arrange()
	else:
		closed.emit()
		queue_free()
	return true
