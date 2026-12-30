"""Portable, standard-library camera/landmark validation. A gate, not a reconstruction solver."""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from pathlib import Path
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    d=math.sqrt(dot(a,a))
    if d<1e-10:raise ValueError("Degenerate direction")
    return tuple(x/d for x in a)
def require(cond,msg):
    if not cond:raise ValueError(msg)
def vec(a,n):return isinstance(a,list) and len(a)==n and all(isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in a)
def projection(world,camera,w,h):
    require(vec(world,3),"Invalid world point")
    pos=camera["position"];target=camera["target"];fov=camera["fov_degrees"]
    require(vec(pos,3) and vec(target,3) and 1<fov<170,"Invalid camera")
    forward=unit(sub(target,pos));right=unit(cross(forward,(0,1,0)));up=cross(right,forward)
    delta=sub(world,pos);z=dot(delta,forward)
    require(z>0.01,"Landmark behind camera")
    focal=h/(2*math.tan(math.radians(fov)/2))
    return (w/2+focal*dot(delta,right)/z,h/2-focal*dot(delta,up)/z)
def distance(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def line_dist(p,a,b):
    v=sub(b,a);n=math.hypot(*v)
    require(n>1e-6,"Degenerate observed line")
    return abs(v[0]*(a[1]-p[1])-(a[0]-p[0])*v[1])/n
def rms(v):return math.sqrt(sum(x*x for x in v)/len(v)) if v else None
def file_evidence(root,ref):
    require(isinstance(ref,dict),"Malformed evidence")
    rel=ref.get("path","");require(isinstance(rel,str) and rel and not rel.startswith("/") and "\\" not in rel and ":" not in rel and ".." not in rel.split("/"),"Unsafe evidence path")
    path=(root/rel).resolve();require(path.is_relative_to(root.resolve()) and path.is_file(),"Missing/outside evidence")
    require(hashlib.sha256(path.read_bytes()).hexdigest()==ref.get("sha256"),"Evidence SHA mismatch")
def validate(p,root):
    require(p.get("schema")==1,"Schema")
    w,h=p["image_size"];require(isinstance(w,int) and isinstance(h,int) and w>0 and h>0,"Invalid image dimensions")
    require(p.get("units")=="m","Units must be metres")
    evidence=p.get("evidence",{})
    require(isinstance(evidence,dict),"Evidence object")
    for e in evidence.values():file_evidence(root,e)
    scale=p.get("scale",{});scale_ok=scale.get("status") in ("measured","known_synthetic") and scale.get("evidence_id") in evidence and isinstance(scale.get("meters"),(int,float)) and not isinstance(scale.get("meters"),bool) and math.isfinite(scale["meters"]) and scale["meters"]>0 and isinstance(scale.get("anchor"),str) and bool(scale["anchor"].strip())
    groups={"fit":[],"holdout":[]};counts={"fit":{"point":0,"line":0},"holdout":{"point":0,"line":0}};ids=set();excluded=[];rows=[]; anchors={"fit":set(),"holdout":set()}
    for a in p["landmarks"]:
        aid=a.get("id");require(isinstance(aid,str) and aid and aid not in ids,"Duplicate/invalid landmark ID");ids.add(aid)
        require(isinstance(a.get("moving"),bool),"Missing moving flag")
        if a["moving"]:
            require(a.get("role")=="excluded" and a.get("exclusion_reason"),"Moving item cannot participate in fit/holdout")
            excluded.append(aid);continue
        role=a.get("role");require(role in groups,"Static landmark must be fit or holdout")
        typ=a.get("type");require(typ in ("point","line"),"Unknown observation type")
        require(a.get("evidence_id") in evidence,"Landmark lacks pinned source")
        if typ=="point":
            require(vec(a["observed"],2),"Bad image point");pred=projection(a["world"],p["camera"],w,h);error=distance(pred,a["observed"]);extra={"endpoint_rms_px":error}
        else:
            require(len(a["observed"])==2 and all(vec(x,2) for x in a["observed"]) and len(a["world"])==2,"Bad observed line")
            aa,bb=a["observed"];x,y=[projection(v,p["camera"],w,h) for v in a["world"]];normal=rms([line_dist(x,aa,bb),line_dist(y,aa,bb)])
            endpoint=min(rms([distance(x,aa),distance(y,bb)]),rms([distance(x,bb),distance(y,aa)]))
            error=max(normal,endpoint);extra={"normal_rms_px":normal,"endpoint_rms_px":endpoint}
        world_points=[a["world"]] if typ=="point" else a["world"]
        anchor_keys={tuple(round(float(v),8) for v in x) for x in world_points}
        require(not anchor_keys & anchors["holdout" if role=="fit" else "fit"],"Fit/holdout share world anchor")
        anchors[role].update(anchor_keys)
        groups[role].append(error);counts[role][typ]+=1;rows.append({"id":aid,"role":role,"type":typ,"residual_px":error,**extra})
    metrics={r:{"count":len(v),"rms_px":rms(v),"max_px":max(v) if v else None,"types":counts[r]} for r,v in groups.items()}
    policy=p["thresholds_px"];fit_ok=True
    for role in groups:
        t=policy[role]
        require(all(isinstance(t[k],(float,int)) and not isinstance(t[k],bool) and math.isfinite(t[k]) and t[k]>0 for k in ("rms","max")),"Bad threshold")
        enough=counts[role]["point"]>=2 and counts[role]["line"]>=1
        fit_ok=fit_ok and enough and metrics[role]["rms_px"]<=t["rms"] and metrics[role]["max_px"]<=t["max"]
    checks=p.get("qa",{})
    required=("silhouette","depth_uncertainty","geometry","materials","editable_scene")
    qa_ok=all(isinstance(checks.get(k),dict) and checks[k].get("status")=="pass" and checks[k].get("evidence_id") in evidence and isinstance(checks[k].get("scope"),str) and checks[k]["scope"].strip() for k in required)
    ready=bool(scale_ok and fit_ok and qa_ok)
    return {"technical_ready":ready,"release_authorized":False,"scale_verified":bool(scale_ok),"fit_holdout_pass":fit_ok,"qa_evidence_pass":qa_ok,"metrics":metrics,"excluded_moving":excluded,"landmarks":rows,"note":"Numerical and evidence-contract gate only. No authorization, exact unseen geometry, independent human acceptance, or automatic reconstruction claim."}
def main():
    a=argparse.ArgumentParser();a.add_argument("packet",type=Path);a.add_argument("--root",type=Path,required=True);ns=a.parse_args()
    try:
        o=validate(json.loads(ns.packet.read_text()),ns.root);print(json.dumps(o,indent=2));return 0 if o["technical_ready"] else 1
    except Exception as e:print(json.dumps({"technical_ready":False,"release_authorized":False,"error":str(e)}));return 2
if __name__=="__main__":sys.exit(main())
