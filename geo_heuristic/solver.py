import sys, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *

def solve(inst,starts=12):
    n=len(inst["nodes"]); front=[]
    for seed in range(starts):
        rng=random.Random(seed+17); unvisited=set(range(1,n)); route=[0]; cur=0
        while unvisited:
            cand=[j for j in unvisited if feasible(inst,cur,j)]
            if not cand: break
            cand.sort(key=lambda j:edge_cost(inst,cur,j)[0]*(1+rng.random()*0.22))
            nxt=cand[0]; route.append(nxt); unvisited.remove(nxt); cur=nxt
        if not unvisited and feasible(inst,cur,0):
            obj=evaluate(inst,route+[0])
            if obj: add_pareto(front,route_item(route+[0],obj))
    return front,{"starts":starts,"complete_routes":len(front)}
