import sys;sys.path.insert(0,'/home/claude/conv')
from fbx import parse
import numpy as np,json,struct,base64,io
from PIL import Image
top=parse(sys.argv[1])
F=lambda nodes,n:[x for x in nodes if x['n']==n]
objs=F(top,'Objects')[0]['c'];conns=F(top,'Connections')[0]['c'];O={o['p'][0]:o for o in objs}
geo=[o for o in objs if o['n']=='Geometry'][0]
def arr(node,name):return np.array(F(node['c'],name)[0]['p'][0])
V=arr(geo,'Vertices').reshape(-1,3);PVI=arr(geo,'PolygonVertexIndex')
le=lambda n:F(geo['c'],n)[0]
LN=le('LayerElementNormal');Nr=arr(LN,'Normals').reshape(-1,3);nmap=F(LN['c'],'MappingInformationType')[0]['p'][0];nref=F(LN['c'],'ReferenceInformationType')[0]['p'][0]
LU=le('LayerElementUV');UV=arr(LU,'UV').reshape(-1,2);UVI=arr(LU,'UVIndex')
print('verts',len(V),'pvi',len(PVI),nmap,nref)
# triangulate polygons (fan)
tris=[];pv=[];start=0
for i,x in enumerate(PVI):
  if x<0:
    poly=list(range(start,i+1))
    for k in range(1,len(poly)-1):tris.append((poly[0],poly[k],poly[k+1]))
    start=i+1
vid=np.where(PVI<0,~PVI,PVI)
nrm=Nr if nmap=='ByPolygonVertex' and nref=='Direct' else Nr[arr(LN,'NormalsIndex')] if nmap=='ByPolygonVertex' else Nr[vid]
uvs=UV[UVI]
# dedupe (vertex, uv)
key={};VI=[];newid=np.zeros(len(PVI),int)
q=np.round(uvs*4096).astype(np.int64)
for c in range(len(PVI)):
  k=(vid[c],q[c,0],q[c,1])
  if k not in key:key[k]=len(VI);VI.append(c)
  newid[c]=key[k]
VI=np.array(VI);print('unique',len(VI))
P0=V[vid[VI]];N0=nrm[VI];U0=uvs[VI];T=newid[np.array(tris)]
# acumular normales por vértice único (suavizado)
Nacc=np.zeros_like(P0);np.add.at(Nacc,newid,nrm);N0=Nacc/np.maximum(1e-9,np.linalg.norm(Nacc,axis=1,keepdims=True))
# huesos y skin
models={k:o for k,o in O.items() if o['n']=='Model'};name={k:o['p'][1].split('\x00')[0].split(':')[-1] for k,o in models.items()}
clusters={k:o for k,o in O.items() if o['n']=='Deformer' and o['p'][2]=='Cluster'}
cl_bone={}
for c in conns:
  if c['p'][0]=='OO' and c['p'][1] in models and c['p'][2] in clusters:cl_bone[c['p'][2]]=c['p'][1]
NB=len(V);WT=[{} for _ in range(NB)];BW={};BWname={}
for cid,c in clusters.items():
  b=name[cl_bone[cid]];TL=np.array(F(c['c'],'TransformLink')[0]['p'][0]).reshape(4,4).T;BW[b]=TL
  ids=F(c['c'],'Indexes');
  if not ids:continue
  for i,w in zip(ids[0]['p'][0],F(c['c'],'Weights')[0]['p'][0]):WT[i][b]=WT[i].get(b,0)+w
print('bones',len(BW))
# CJ bind (glb)
exec(open('/home/claude/conv/cj.py').read().split("BW={n:np.linalg.inv(IBM[k])")[0])
CJBW={n:np.linalg.inv(IBM[k]) for k,n in enumerate(JNs)}
def nrmR(R):return R/np.linalg.norm(R,axis=0)
# jerarquía de huesos del nuevo personaje
par={}
for c in conns:
  if c['p'][0]=='OO' and c['p'][1] in models and c['p'][2] in models:par[name[c['p'][1]]]=name[c['p'][2]]
order=[];seen=set()
def visit(b):
  if b in seen or b not in BW:return
  if par.get(b) in BW:visit(par[b])
  seen.add(b);order.append(b)
for b in BW:visit(b)
TT={}
for b in order:
  Rn=nrmR(BW[b][:3,:3]);p=par.get(b)
  if p in TT:
    Rp=nrmR(BW[p][:3,:3]);loc=Rp.T@(BW[b][:3,3]-BW[p][:3,3]);Pt=TT[p][:3,3]+nrmR(TT[p][:3,:3])@loc
    Rt=nrmR(CJBW[b][:3,:3]) if b in CJBW else nrmR(TT[p][:3,:3])@(Rp.T@Rn)
  else:Pt=BW[b][:3,3];Rt=nrmR(CJBW[b][:3,:3]) if b in CJBW else Rn
  M=np.eye(4);M[:3,:3]=Rt*np.linalg.norm(BW[b][:3,:3],axis=0);M[:3,3]=Pt;TT[b]=M
SK={b:TT[b]@np.linalg.inv(BW[b]) for b in BW}
src=vid[VI];P=np.zeros_like(P0);N=np.zeros_like(N0)
for i in range(len(P0)):
  ws=WT[src[i]];tot=sum(ws.values()) or 1
  for b,w in ws.items():M=SK[b];P[i]+=w/tot*(M[:3,:3]@P0[i]+M[:3,3]);N[i]+=w/tot*(M[:3,:3]@N0[i])
N/=np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
pos=lambda b:TT[b][:3,3]
y0=P[:,1].min();s=0.92/(pos('LeftUpLeg')[1]-y0);Pm=(P-np.array([0,y0,0]))*s;Jp=lambda b:(pos(b)-np.array([0,y0,0]))*s
print('height m',Pm[:,1].max(),'tris',len(T),'verts',len(Pm))
meta={}
for sd,S in (('L','Left'),('R','Right')):
  meta['sh'+sd]=Jp(S+'Arm').tolist();meta['el'+sd]=Jp(S+'ForeArm').tolist();meta['wr'+sd]=Jp(S+'Hand').tolist()
  meta['hc'+sd]=((Jp(S+'Hand')+Jp(S+'HandIndex1'))/2).tolist() if S+'HandIndex1' in TT else Jp(S+'Hand').tolist()
  meta['hip'+sd]=Jp(S+'UpLeg').tolist();meta['kn'+sd]=Jp(S+'Leg').tolist();meta['an'+sd]=Jp(S+'Foot').tolist()
meta['neck']=Jp('Head').tolist();meta['top']=float(Pm[:,1].max());meta['s']=float(s);meta['tex']=1;meta['smooth']=1
JN=['hips','torso','head','la','le','ra','re','lt','lk','rt','rk']
def jm(n):
  if n=='Hips':return 'hips'
  if n.startswith(('Spine','LeftShoulder','RightShoulder','Neck')):return 'torso'
  if n.startswith('Head'):return 'head'
  sd='l' if n.startswith('Left') else 'r';b=n[4:] if sd=='l' else n[5:]
  if b=='Arm':return sd+'a'
  if b.startswith(('ForeArm','Hand')):return sd+'e'
  if b=='UpLeg':return sd+'t'
  if b.startswith(('Leg','Foot','Toe')):return sd+'k'
  return 'hips'
SI=np.zeros((len(P),4),np.float32);SW=np.zeros((len(P),4),np.float32)
for i in range(len(P)):
  a2={}
  for b,w in WT[src[i]].items():jn=JN.index(jm(b));a2[jn]=a2.get(jn,0)+w
  it=sorted(a2.items(),key=lambda a:-a[1])[:4];tot=sum(w for _,w in it) or 1
  for k,(jn,w) in enumerate(it):SI[i,k]=jn;SW[i,k]=w/tot
# textura difusa
vids=[o for o in objs if o['n']=='Video'];tex=None
for v in vids:
  fn=F(v['c'],'RelativeFilename')[0]['p'][0];print('video',fn)
cands=[v for v in vids if any(k in F(v['c'],'RelativeFilename')[0]['p'][0].lower() for k in('diffuse','basecolor','albedo','_d.'))] or vids
cont=F(cands[0]['c'],'Content')[0]['p'][0];im=Image.open(io.BytesIO(cont)).convert('RGB');im.thumbnail((2048,2048));tex='chr_new.jpg';im.save('/home/claude/sim/tex/'+tex,quality=90);print('tex',im.size)
U=U0.copy();U[:,1]=1-U[:,1]
blob=bytearray()
def add(b):
  while len(blob)%4:blob.append(0)
  o=len(blob);blob.extend(b);return o
it=np.uint16 if len(Pm)<65536 else np.uint32
hd={'n':len(Pm),'t':len(T),'P':add(Pm.astype(np.float32).tobytes()),'N':add(N.astype(np.float32).tobytes()),'U':add(U.astype(np.float32).tobytes()),'SI':add(SI.tobytes()),'SW':add(SW.tobytes()),'I':add(T.astype(it).tobytes()),'I32':it==np.uint32,'G':[[0,len(T)*3,0]],'tex':[tex],'meta':meta,'JN':JN}
h=json.dumps(hd).encode()
while len(h)%4:h+=b' '
open('/home/claude/sim/chr_new.js','w').write('window.CHR_B64="'+base64.b64encode(struct.pack('<I',len(h))+h+bytes(blob)).decode()+'";')
print('ok',len(blob))
