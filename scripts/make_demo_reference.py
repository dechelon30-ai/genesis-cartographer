"""Author a reproducible projection drawing and known synthetic validation packet."""
import hashlib,json,math,sys
from pathlib import Path
from packet import projection,dot,sub,unit
R=Path(__file__).resolve().parents[1];D=R/'demo';scene=json.loads((D/'scene.json').read_text());camera=scene['camera'];W,H=800,600
def project(p):return projection(list(p),camera,W,H)
def rgba(hex,f):
    v=[int(hex[i:i+2],16) for i in (1,3,5)];return '#'+''.join(f'{min(255,max(0,int(x*f))):02x}' for x in v)
faces=[];forward=unit(sub(camera['target'],camera['position']))
idxs=[((0,1,3,2),.72),((4,6,7,5),.94),((0,4,5,1),.82),((2,3,7,6),.9),((0,2,6,4),.78),((1,5,7,3),1.04)]
for o in scene['objects']:
    x,y,z=o['position'];sx,sy,sz=[v/2 for v in o['size']]
    c=scene['materials'][o['material']]['color'];alpha=scene['materials'][o['material']].get('opacity',1)
    if o['type']=='sphere':
        p=project(o['position']);dep=dot(sub(o['position'],camera['position']),forward)
        edge=project([x+sx,y,z]);r=abs(edge[0]-p[0])+4
        faces.append((dep,f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="{r:.1f}" ry="{r*.9:.1f}" fill="{c}" stroke="#566746" stroke-width="1"/>'));continue
    vs=[(x+ix*sx,y+iy*sy,z+iz*sz) for ix in [-1,1] for iy in [-1,1] for iz in [-1,1]]
    for ids,f in idxs:
        verts=[vs[i] for i in ids];dep=sum(dot(sub(v,camera['position']),forward) for v in verts)/4;poly=' '.join(f'{a:.1f},{b:.1f}' for a,b in map(project,verts));faces.append((dep,f'<polygon points="{poly}" fill="{rgba(c,f)}" fill-opacity="{alpha}" stroke="#4e6158" stroke-opacity=".5" stroke-width=".8"/>'))
body=''.join(v for _,v in sorted(faces,reverse=True))
(D/'reference.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>Original synthetic pavilion projection drawing</title><rect width="800" height="600" fill="#e1e9df"/>{body}</svg>\n')
def ref(path):return {'path':path.relative_to(R).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
landmarks=[]
samples=[('A','fit','point',[-3,0,-2.5]),('B','fit','point',[2.8,3,1]),('C','fit','line',[[-2.8,0,1],[-2.8,3,1]]),('D','holdout','point',[3,3.15,-.8]),('E','holdout','point',[2.3,.64,2.1]),('F','holdout','line',[[-3,3,-2.5],[3,3,-2.5]])]
for i,r,t,world in samples:
    obs=[round(v,5) for v in project(world)] if t=='point' else [[round(v,5) for v in project(x)] for x in world]
    landmarks.append({'id':i,'role':r,'type':t,'world':world,'observed':obs,'moving':False,'evidence_id':'reference'})
landmarks.append({'id':'movable-decoration','role':'excluded','moving':True,'exclusion_reason':'Synthetic furniture/props not used as camera anchors.'})
packet={'schema':1,'units':'m','image_size':[W,H],'camera':camera,'scale':{'status':'known_synthetic','meters':8,'anchor':'authored plaza width','evidence_id':'scene'},'evidence':{'scene':ref(D/'scene.json'),'reference':ref(D/'reference.svg')},'landmarks':landmarks,'thresholds_px':{'fit':{'rms':.1,'max':.2},'holdout':{'rms':.1,'max':.2}},'qa':{k:{'status':'unknown','scope':'Human/actual browser verification not performed; demo authored geometry only.'} for k in ('silhouette','depth_uncertainty','geometry','materials','editable_scene')}}
(D/'packet.json').write_text(json.dumps(packet,indent=2)+'\n')
