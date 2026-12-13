import sys, math, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *

def initial_route(inst,rng):
    n=len(inst["nodes"])
    for _ in range(80):
        remaining=set(range(1,n)); route=[0]; cur=0
        while remaining:
            cand=[j for j in remaining if feasible(inst,cur,j)]
            if not cand: break
            cand.sort(key=lambda j:edge_cost(inst,cur,j)[0]*(1+rng.random()*.35))
            j=cand[0]; route.append(j); remaining.remove(j); cur=j
        if not remaining and feasible(inst,cur,0): return route+[0]
    return None

def solve(inst,iterations=12000,restarts=8,seed=41):
    rng=random.Random(seed); n=len(inst["nodes"]); front=[]
    for rep in range(restarts):
        current=initial_route(inst,rng)
        if current is None: continue
        cur=evaluate(inst,current)
        if cur is None: continue
        for it in range(max(1,iterations//restarts)):
            t=3.0*(1-it/max(1,iterations/restarts))+0.04; cand=current[:]
            i,j=sorted(rng.sample(range(1,n),2))
            if rng.random()<.5: cand[i],cand[j]=cand[j],cand[i]
            else: cand[i:j+1]=reversed(cand[i:j+1])
            val=evaluate(inst,cand)
            if val is None: continue
            weights=[rng.uniform(.2,1.0),rng.uniform(.2,1.0),rng.uniform(.1,.9)]
            def score(v): return weights[0]*v[0]+weights[1]*v[1]*8+weights[2]*v[2]*10
            delta=score(val)-score(cur)
            if delta<0 or rng.random()<math.exp(-delta/max(t,1e-9)): current,cur=cand,val
            add_pareto(front,route_item(current,cur))
    return front,{"iterations":iterations,"restarts":restarts,"seed":seed}
