"""Funciones comunes para el problema de rutas multiobjetivo."""
import json, math, random
from pathlib import Path

def load_instance(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def on_segment(a,b,p,eps=1e-9):
    return min(a[0],b[0])-eps <= p[0] <= max(a[0],b[0])+eps and min(a[1],b[1])-eps <= p[1] <= max(a[1],b[1])+eps

def segments_intersect(a,b,c,d):
    o1,o2,o3,o4=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if ((o1>0 and o2<0) or (o1<0 and o2>0)) and ((o3>0 and o4<0) or (o3<0 and o4>0)): return True
    return (abs(o1)<1e-9 and on_segment(a,b,c)) or (abs(o2)<1e-9 and on_segment(a,b,d)) or (abs(o3)<1e-9 and on_segment(c,d,a)) or (abs(o4)<1e-9 and on_segment(c,d,b))

def point_in_polygon(p, poly):
    x,y=p; inside=False
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        if ((y1>y)!=(y2>y)) and x < (x2-x1)*(y-y1)/(y2-y1+1e-15)+x1: inside=not inside
    return inside

def segment_hits_polygon(a,b,poly):
    if point_in_polygon(a,poly) or point_in_polygon(b,poly): return True
    return any(segments_intersect(a,b,poly[i],poly[(i+1)%len(poly)]) for i in range(len(poly)))

def edge_cost(inst,i,j):
    nodes=inst["nodes"]; a=nodes[i]; b=nodes[j]
    dist=math.dist(a,b)
    midpoint=((a[0]+b[0])/2,(a[1]+b[1])/2)
    def point_segment_distance(p, u, v):
        dx,dy=v[0]-u[0],v[1]-u[1]; den=dx*dx+dy*dy
        t=0.0 if den==0 else max(0.0,min(1.0,((p[0]-u[0])*dx+(p[1]-u[1])*dy)/den))
        q=(u[0]+t*dx,u[1]+t*dy)
        return math.dist(p,q)
    risk=0.15+0.025*dist
    for poly in inst["no_fly"]:
        boundary=min(point_segment_distance(midpoint,poly[k],poly[(k+1)%len(poly)]) for k in range(len(poly)))
        risk += 1.5*max(0.0,(10.0-boundary)/10.0)
    energy=dist*(1.0+0.08*((i*7+j*3)%5))
    return (dist,risk,energy)

def feasible(inst,i,j):
    a,b=inst["nodes"][i],inst["nodes"][j]
    return not any(segment_hits_polygon(a,b,p) for p in inst["no_fly"])

def evaluate(inst, route):
    dist=risk=energy=0.0
    for a,b in zip(route,route[1:]):
        if not feasible(inst,a,b): return None
        x,y,z=edge_cost(inst,a,b); dist+=x; risk+=y; energy+=z
    capacity=inst.get("battery_capacity",30.0)
    charges=max(0, math.ceil(energy/capacity)-1)
    return (round(dist,4),round(risk,4),charges,round(energy,4))

def dominates(a,b):
    return all(x<=y for x,y in zip(a[:3],b[:3])) and any(x<y for x,y in zip(a[:3],b[:3]))

def add_pareto(front,item):
    obj=item["objectives"]
    if any(dominates(x["objectives"],obj) for x in front): return
    front[:]=[x for x in front if not dominates(obj,x["objectives"])]
    if not any(x["route"]==item["route"] for x in front): front.append(item)

def route_item(route,obj):
    return {"route":route,"objectives":[obj[0],obj[1],obj[2]],"energy":obj[3]}
