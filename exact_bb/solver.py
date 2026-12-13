import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *

def solve(inst,node_limit=250000):
    n=len(inst["nodes"]); front=[]; visited=0; best_dist=float("inf")
    min_out=[min((edge_cost(inst,i,j)[0] for j in range(n) if j!=i and feasible(inst,i,j)),default=0) for i in range(n)]
    def dfs(route,used,d,r,e):
        nonlocal visited,best_dist
        if visited>=node_limit: return
        visited+=1; cur=route[-1]
        if len(used)==n:
            if feasible(inst,cur,0):
                obj=evaluate(inst,route+[0])
                if obj:
                    add_pareto(front,route_item(route+[0],obj)); best_dist=min(best_dist,obj[0])
            return
        remaining=[i for i in range(n) if i not in used]
        lower=d+sum(min_out[i] for i in remaining)
        if lower>best_dist: return
        candidates=sorted((j for j in remaining if feasible(inst,cur,j)),key=lambda j:edge_cost(inst,cur,j)[0])
        for j in candidates:
            x,y,z=edge_cost(inst,cur,j)
            if d+x+sum(min_out[k] for k in remaining if k!=j)>best_dist: continue
            dfs(route+[j],used|{j},d+x,r+y,e+z)
    dfs([0],{0},0.0,0.0,0.0)
    return front,{"nodes_expanded":visited,"node_limit":node_limit,"complete":visited<node_limit}
