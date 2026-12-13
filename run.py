import sys, csv, json, time, tracemalloc, statistics, math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from common import load_instance, dominates
from exact_bb.solver import solve as exact
from geo_heuristic.solver import solve as geo
from metaheuristic.solver import solve as meta

def hypervolume_2d(front,ref):
    pts=sorted({(x["objectives"][0],x["objectives"][1]) for x in front})
    area=0.0; best_y=ref[1]
    for x,y in pts:
        if x>=ref[0] or y>=best_y: continue
        area+=(ref[0]-x)*(best_y-y); best_y=y
    return area

def diversity(front):
    pts=[x["objectives"] for x in front]
    if len(pts)<2: return 0.0
    vals=[]
    for i,p in enumerate(pts):
        ds=[math.sqrt(sum((p[k]-q[k])**2 for k in range(3))) for j,q in enumerate(pts) if i!=j]
        vals.append(min(ds))
    return statistics.mean(vals)

def main():
    rows=[]; summary={}
    for file in sorted((ROOT/"instances").glob("*.json")):
        inst=load_instance(file); n=len(inst["nodes"])-1; summary[file.stem]={}
        for name,fn in [("exact_bb",exact),("geo_heuristic",geo),("metaheuristic",meta)]:
            times=[]; peaks=[]; fronts=[]; extras=[]
            for rep in range(5):
                tracemalloc.start(); t0=time.perf_counter()
                if name=="exact_bb": front,extra=fn(inst,node_limit=2500 if n==10 else 600)
                elif name=="geo_heuristic": front,extra=fn(inst,starts=8+rep)
                else: front,extra=fn(inst,iterations=1600,restarts=4,seed=100+rep)
                elapsed=time.perf_counter()-t0
                _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
                times.append(elapsed); peaks.append(peak/1024/1024); fronts.append(front); extras.append(extra)
                rows.append({"N":n,"algorithm":name,"replica":rep+1,"time_s":elapsed,"peak_memory_mb":peak/1024/1024,"pareto_solutions":len(front)})
            merged=[]
            for f in fronts:
                for x in f:
                    if not any(dominates(y["objectives"],x["objectives"]) for y in merged):
                        merged=[y for y in merged if not dominates(x["objectives"],y["objectives"])]
                        if not any(y["route"]==x["route"] for y in merged): merged.append(x)
            ref=(max(1,max((x["objectives"][0] for x in merged),default=1)*1.1),max(1,max((x["objectives"][1] for x in merged),default=1)*1.1))
            summary[file.stem][name]={"mean_time_s":statistics.mean(times),"mean_peak_memory_mb":statistics.mean(peaks),"pareto_count":len(merged),"hypervolume_2d":hypervolume_2d(merged,ref),"diversity_3d":diversity(merged),"details":extras,"front":merged}
    for instance_key,algorithms in summary.items():
        all_items=[item for result in algorithms.values() for item in result["front"]]
        ref=(max(1.0,max((x["objectives"][0] for x in all_items),default=1.0)*1.1),max(1.0,max((x["objectives"][1] for x in all_items),default=1.0)*1.1))
        for result in algorithms.values():
            result["hypervolume_2d"]=hypervolume_2d(result["front"],ref); result["hypervolume_reference"]=list(ref)
    with open(ROOT/"results"/"replicas.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with open(ROOT/"results"/"summary.json","w",encoding="utf-8") as f: json.dump(summary,f,indent=2)
    algs=["exact_bb","geo_heuristic","metaheuristic"]
    plt.figure()
    for a in algs:
        xs=sorted(int(k[1:]) for k in summary); ys=[summary[f"n{x}"][a]["mean_time_s"] for x in xs]
        plt.plot(xs,ys,marker="o",label=a)
    plt.yscale("log"); plt.xlabel("Número de destinos (N)"); plt.ylabel("Tiempo medio (s, escala log)"); plt.title("Tiempo medio de ejecución"); plt.grid(True,which="both",alpha=.3); plt.legend(); plt.tight_layout(); plt.savefig(ROOT/"results"/"tiempo_vs_n.png",dpi=160); plt.close()
    for metric,filename,ylabel in [("hypervolume_2d","hipervolumen.png","Hipervolumen 2D (distancia-riesgo)"),("diversity_3d","diversidad.png","Diversidad (distancia media mínima 3D)")]:
        plt.figure()
        for a in algs:
            xs=sorted(int(k[1:]) for k in summary); ys=[summary[f"n{x}"][a][metric] for x in xs]
            plt.plot(xs,ys,marker="o",label=a)
        plt.xlabel("Número de destinos (N)"); plt.ylabel(ylabel); plt.title(ylabel); plt.grid(True,alpha=.3); plt.legend(); plt.tight_layout(); plt.savefig(ROOT/"results"/filename,dpi=160); plt.close()
    print("Experimentos terminados. Resultados en results/")
if __name__=="__main__": main()
