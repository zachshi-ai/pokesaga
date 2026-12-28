extends Control
## Only the title screen may replace the active journey. Import and
## previous-copy recovery both go through the same inspect/confirm step.
signal closed(changed:bool)
const UI:=preload("res://core/field_ui.gd")
const Save:=preload("res://core/save_game.gd")
const Copy:=preload("res://core/travel_copy.gd")
const Progress:=preload("res://core/journey_summary.gd")
var current:Dictionary
var preview:Dictionary={}
var recovering:=false
var waiting:=false
var export_data:Dictionary={}
var callback
var message:Label

func start()->void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	current=Save.existing()
	render()

func render(note:="")->void:
	UI.clear(self)
	var page:=UI.sheet(self)
	var confirm:=not preview.is_empty()
	var heading:=("恢复上一份" if recovering else "确认导入") if confirm else "存档管理"
	var local:="保存在此浏览器" if OS.has_feature("web") else "保存在本机"
	UI.header(page,heading,"待恢复的进度" if confirm else local,handle_back,5)
	var data:Dictionary=preview.journey if confirm else current
	var card:=Panel.new()
	card.add_theme_stylebox_override("panel",UI.box(UI.CARD,UI.LINE,8))
	UI.place(page,card,10,56,460,113)
	var exists:=not data.is_empty()
	if exists:
		var location:=str(data.get("location_label",data.map))
		var title:=UI.label(location,16)
		title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(card,title,12,4,277,23)
		var marks:=Progress.progress(data,data.region)
		UI.place(card,UI.label("%s    ·    相册 %d 张"%[marks,data.get("alola_photos",[]).size()],12,UI.GREEN),13,29,277,22)
		var hour:=int(data.get("play_time",0))/3600
		var minute:=int(data.get("play_time",0))%3600/60
		var stamp:="旅程  %d 小时 %d 分钟"%[hour,minute] if hour or minute else "尚无时长记录"
		if int(data.get("saved_at",0))>0:
			var zone:=int(Time.get_time_zone_from_system().bias)*60
			var dt:=Time.get_datetime_string_from_unix_time(int(data.saved_at)+zone,true)
			stamp="%s   ·   %d 小时 %02d 分钟"%[dt.left(16),hour,minute]
		UI.place(card,UI.label(stamp,13,UI.MUTED),13,54,277,22)
		var team:Array=data.get("party",[]).filter(func(m):return m is Dictionary and not m.is_empty())
		var totals:=preload("res://core/dex_variants.gd").preview_totals(data)
		UI.place(card,UI.label("同行 %d   ·   见过 %d   ·   已捕获 %d"%[team.size(),totals.seen,totals.caught],13),13,79,277,25)
		if team.is_empty():UI.place(card,UI.glyph(5),343,25,60,60)
		else:
			for i in team.size():
				var span:=52 if team.size()<=6 else 37
				var columns:=3 if team.size()<=6 else 4
				UI.place(card,UI.member_portrait(team[i]),293+(i%columns)*span,2+(i/columns)*span,span,span)
	else:
		UI.center(card,"此设备还没有可用的存档",18,UI.INK,8,14,444,41)
		UI.center(card,"选择导入存档，或返回标题开始新的冒险。",14,UI.MUTED,8,59,444,33)
	message=UI.wrapped("",14,UI.INK)
	message.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	message.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(page,message,15,171,450,67)
	if confirm:
		var warn:="当前存档将保留为上一份。" if not current.is_empty() else "确认后可从标题页继续冒险。"
		if int(preview.get("missing",0))>0:warn+="  其中 %d 张照片缺少原图。"%preview.missing
		message.text="使用这份进度吗？\n"+warn
		var cancel:=UI.button("取消",handle_back)
		UI.place(page,cancel,12,248,222,56)
		UI.place(page,UI.button("确认恢复" if recovering else "确认导入",accept,true),244,248,224,56)
		cancel.grab_focus()
		return
	message.text=note if note!="" else "换设备时先导出，再到另一台设备导入。\n新开冒险或导入存档时，游戏会保留上一份进度。"
	if OS.has_feature("web") and note=="" and not OS.is_userfs_persistent():
		message.text="浏览器无法长期保留进度。离开前请导出存档。"
	var out:=UI.button("导出存档",export_copy,exists)
	var incoming:=UI.button("导入存档",import_copy,not exists)
	var recover:=UI.button("恢复上一份",previous)
	for button in [out,incoming,recover]:
		button.add_theme_font_size_override("font_size",15)
		UI.place(page,button,10+155*[out,incoming,recover].find(button),248,150,56)
	out.disabled=not exists
	recover.disabled=not FileAccess.file_exists(Save.slot+".previous")
	(out if exists else incoming).grab_focus()

func previous()->void:
	if waiting:return
	var past:=Save.previous()
	var why:=Copy.check(past)
	if why!="":render(why);return
	preview={"journey":past}
	recovering=true
	render()

func accept()->void:
	if preview.is_empty() or waiting or is_queued_for_deletion():return
	waiting=true
	if Copy.install(preview):
		close(true)
		return
	waiting=false
	preview={}
	render("写入失败。请检查可用空间，当前进度没有替换。")

func show_preview(result:Dictionary)->void:
	waiting=false
	if is_queued_for_deletion():return
	if result.has("error"):
		preview={}
		render(result.error)
		return
	preview=result
	recovering=false
	render()

func ask_native(save:bool,filename:String="")->void:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE):
		render("此平台不支持系统文件选择器。")
		return
	waiting=true
	var mode:=DisplayServer.FILE_DIALOG_MODE_SAVE_FILE if save else DisplayServer.FILE_DIALOG_MODE_OPEN_FILE
	var title:="导出 PokeSaga 存档" if save else "导入 PokeSaga 存档"
	var err:=DisplayServer.file_dialog_show(title,"",filename,false,mode,PackedStringArray(["*.json;PokeSaga;application/json"]),selected.bind(save))
	if err!=OK:
		waiting=false
		export_data={}
		render("未能打开系统文件选择器。")

func selected(ok:bool,paths:PackedStringArray,_idx:int,save:bool)->void:
	if not waiting:return
	waiting=false
	if not ok or paths.is_empty():
		export_data={}
		render("已取消，存档没有改动。")
	elif save:
		var success:=Copy.write_file(paths[0],export_data.bytes)
		after_export("已导出存档。" if success else "未能写入，请换一个保存位置。")
	else:show_preview(Copy.read_file(paths[0]))

func export_copy()->void:
	if waiting or current.is_empty():return
	export_data=Copy.pack(current)
	if export_data.has("error"):
		render(export_data.error)
		export_data={}
		return
	var name:="PokeSaga-"+Time.get_datetime_string_from_system(false,true).replace(":","").replace(" ","-")+".json"
	if OS.has_feature("web"):
		JavaScriptBridge.download_buffer(export_data.bytes,name,"application/json")
		after_export("已请求下载存档，请在浏览器的下载列表确认。")
	else:ask_native(true,name)

func after_export(note:String)->void:
	var missing:=int(export_data.get("missing",0))
	if missing>0:note+="\n相册中有 %d 张照片缺少原图。"%missing
	export_data={}
	render(note)

func import_copy()->void:
	if waiting:return
	if not OS.has_feature("web"):
		ask_native(false)
		return
	var picker=JavaScriptBridge.get_interface("PokeSagaFiles")
	if picker==null:
		render("请使用完整的网页版打开游戏。")
		return
	callback=JavaScriptBridge.create_callback(web_file)
	waiting=true
	message.text="请选择从游戏导出的 JSON 文件。"
	picker.pick(callback,Copy.LIMIT)

func web_file(args:Array)->void:
	if not waiting:return
	waiting=false
	if args.size()!=2:render("未能读取存档。");return
	if str(args[0])=="cancel":render("已取消，存档没有改动。")
	elif str(args[0])=="large":render("请选择不超过 32 MB 的存档。")
	elif str(args[0])!="ok":render("未能读取存档。")
	else:show_preview(Copy.unpack(str(args[1]).to_utf8_buffer()))

func close(changed:bool)->void:
	if is_queued_for_deletion():return
	hide()
	queue_free()
	closed.emit(changed)

func handle_back()->void:
	if waiting:
		if OS.has_feature("web"):
			waiting=false
			render("已取消，存档没有改动。")
		return
	if not preview.is_empty():
		preview={}
		render()
	else:close(false)
