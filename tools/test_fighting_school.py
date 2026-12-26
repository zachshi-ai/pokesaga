"""Verify that every suspension-rail state can still exit and earn the badge."""
from collections import deque,defaultdict
from pathlib import Path
import json
from platinum_gym_route import mat_reach,punches


def survey(doc):
    spec=doc["platinum_gym"]
    bit,reach=mat_reach(doc["physics"]["collision"],{tuple(n["at"])for n in doc["npcs"]})
    start=(12,30),tuple(map(tuple,spec["bags"])),frozenset(map(tuple,spec["tires"]))
    seen={start:0}
    queue=deque([start]);predecessors=defaultdict(set)
    clear=set();win=set();spots=set()
    while queue:
        state=queue.popleft()
        pos,balls,wheels=state
        zone=reach(pos,balls,wheels)
        if not bit((12,30))&zone:raise ValueError(("no exit",state))
        if bit((12,5))&zone:
            win.add(state)
            if not wheels:clear.add(state)
        for at,after,other,vec in punches(spec["strikes"],bit,zone,balls,wheels):
            spots.add((at,vec))
            nxt=at,after,other
            predecessors[nxt].add(state)
            if nxt not in seen:
                seen[nxt]=seen[state]+1
                queue.append(nxt)
    def backtrack(outcomes):
        done=set(outcomes);queue=deque(outcomes)
        while queue:
            for state in predecessors[queue.popleft()]-done:
                queue.append(state);done.add(state)
        return len(seen)-len(done)
    print("Ring states",len(seen),"stances",len(spots),"goal",min(map(seen.get,win)),
          "clear",min(map(seen.get,clear)),"inaccessible leader",backtrack(win),"unclearable",backtrack(clear))
    if backtrack(win):raise ValueError("a reachable punch order blocks the badge")
    if len(spots)!=len(spec["strikes"]):raise ValueError("cannot use all punches")
    if backtrack(clear):raise ValueError("unreachable tires")


if __name__=="__main__":
    survey(json.loads((Path(__file__).resolve().parents[1]/"content/platinum_native/maps/sinnoh_veilstone_city_gym.json").read_text()))
