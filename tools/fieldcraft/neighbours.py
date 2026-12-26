"""Places to stand, facing things worth looking at. Keep local IDs and
source coordinates so the same plots and pickup keys survive an upgrade.
All edits are authored movement cells, independent of render order."""


def station(p,assignments):
    roles={"LOCALID_"+name:point for name,point in assignments.items()}
    for n in p.npcs:
        role=n["local_id"]
        if role not in roles:continue
        x,y=point=roles.pop(role)
        if not p.dry[y,x] or point==p.spawn or point in p.ports:
            raise ValueError((p.id,"bad position",role,point))
        n["at"]=[x,y]
    if roles:raise KeyError((p.id,roles))
    p.reserved.difference_update(p.guests)
    p.guests={tuple(n["at"])for n in p.npcs}
    p.reserved.update(p.guests|p.ports|{p.spawn}|{tuple(r["at"])for r in p.objects})


def reading(p,script,at):
    match=[r for r in p.objects if r.get("source_script")==script]
    if len(match)!=1:raise KeyError((p.id,script))
    match[0]["at"]=list(at)
    p.reserved.add(at)
