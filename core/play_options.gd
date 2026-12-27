extends RefCounted
## Local controls and accessibility choices belong to the device. They do
## not reset on New Game, and do not travel with a copied adventure.
const DEFAULTS:={"pad":0,"mirror":0,"text":1,"music":3,"effects":3}
const MAXIMUM:={"pad":2,"mirror":1,"text":2,"music":3,"effects":3}
const DECIBELS:=[-70.,-18.,-8.,0.]

static func read(slot:String)->Dictionary:
	var file:=ConfigFile.new()
	var values:=DEFAULTS.duplicate()
	if file.load(slot+".controls")!=OK:return values
	for key in values:
		var n=file.get_value("controls",key,values[key])
		if n is int and n>=0 and n<=MAXIMUM[key]:values[key]=n
	return values

static func write(slot:String,values:Dictionary)->bool:
	var file:=ConfigFile.new()
	for key in DEFAULTS:file.set_value("controls",key,int(values.get(key,DEFAULTS[key])))
	return file.save(slot+".controls")==OK

static func apply(game,values:Dictionary)->void:
	game.get_node("FieldButtons").configure(values.pad)
	game._layout_pad()
	var music:int=values.music
	var effects:int=values.effects
	var audio=game.snd
	var enabled:=DisplayServer.get_name()!="headless" and AudioServer.get_driver_name()!="Dummy"
	audio.level=DECIBELS[music]
	audio.music_on=enabled and music!=0
	audio.sfx_on=enabled and effects!=0
	audio.bgm.volume_db=-8.+audio.level
	if not audio.music_on:
		audio.bgm.stop()
	elif not audio.bgm.playing and not audio.cur_key.is_empty() and audio.bgm.stream:
		audio.bgm.play()
	for p in audio.sfx_pool:
		p.volume_db=-6.+DECIBELS[effects]
		if not audio.sfx_on:p.stop()
