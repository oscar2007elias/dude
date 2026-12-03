import sys;sys.path.insert(0,'/home/claude/conv')
from fbx import parse
import numpy as np,json,struct,base64,re
top=parse(sys.argv[1])
def find(nodes,n):return [x for x in nodes if x['n']==n]
objs=find(top,'Objects')[0]['c'];conns=find(top,'Connections')[0]['c']
O={o['p'][0]:o for o in objs}
def props(o):
  r={}
  for p70 in find(o['c'],'Properties70'):
    for P in p70['c']:r[P['p'][0]]=P['p'][4:]
  return r
models={k:o for k,o in O.items() if o['n']=='Model'}
name={k:o['p'][1].split('\x00')[0].split(':')[-1] for k,o in models.items()}
par={};cn_of={}
for c in conns:
  t,a,b=c['p'][0],c['p'][1],c['p'][2]
  if t=='OO' and a in models and b in models:par[a]=b
  if t=='OP' and a in O and O[a]['n']=='AnimationCurveNode' and b in models:cn_of[(b,c['p'][3])]=a
curve_of={}
for c in conns:
  if c['p'][0]=='OP' and c['p'][1] in O and O[c['p'][1]]['n']=='AnimationCurve':curve_of[(c['p'][2],c['p'][3])]=c['p'][1]
def curve(cid):
  o=O[cid];kt=np.array(find(o['c'],'KeyTime')[0]['p'][0],float)/46186158000.;kv=np.array(find(o['c'],'KeyValueFloat')[0]['p'][0],float);return kt,kv
def ev(c,t):kt,kv=c;return np.interp(t,kt,kv)
def eul(v):
  x,y,z=np.radians(v);cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
  Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]);return Rz@Ry@Rx
FP={k:props(o) for k,o in models.items()}
dur=0;anim={}
for (m,pn),cn in cn_of.items():
  ch={}
  for ax in('d|X','d|Y','d|Z'):
    if (cn,ax) in curve_of:c=curve(curve_of[(cn,ax)]);ch[ax]=c;dur=max(dur,c[0].max())
  anim[(m,pn)]=ch
def local(m,t):
  p=FP[m];T=np.array(p.get('Lcl Translation',[0,0,0]),float);R=np.array(p.get('Lcl Rotation',[0,0,0]),float);pre=np.array(p.get('PreRotation',[0,0,0]),float)
  for pn,arr in(('Lcl Translation',T),('Lcl Rotation',R)):
    ch=anim.get((m,pn),{})
    for i,ax in enumerate(('d|X','d|Y','d|Z')):
      if ax in ch and t is not None:arr[i]=ev(ch[ax],t)
  M=np.eye(4);M[:3,:3]=eul(pre)@eul(R);M[:3,3]=T;return M
def fworld(m,t):
  M=local(m,t);return fworld(par[m],t)@M if m in par else M
byn={v:k for k,v in name.items()}
exec(open('/home/claude/conv/cja.py').read().split("for a in [a for a in j['animations']")[0].split("for bn in['Hips'")[0].replace("exec(open('/home/claude/conv/cj.py').read().split(\"print('verts'\")[0])","exec(open('/home/claude/conv/cj.py').read().split(\"print('verts'\")[0])"))
MAP={'hips':'Hips','torso':'Spine2','head':'Head','la':'LeftArm','le':'LeftForeArm','ra':'RightArm','re':'RightForeArm','lt':'LeftUpLeg','lk':'LeftLeg','rt':'RightUpLeg','rk':'RightLeg'}
JN=['hips','torso','head','la','le','ra','re','lt','lk','rt','rk']
bindR={jn:np.linalg.inv(IBM[JNs.index(MAP[jn])])[:3,:3] for jn in JN}
for jn in JN:R=bindR[jn];bindR[jn]=R/np.linalg.norm(R,axis=0)
hr=fworld(byn['Hips'],None)[:3,3];SCf=0.95/hr[1]
print('dur',dur,'hips rest',hr.round(1))
nf=int(round(dur*30))+1;Q=np.zeros((nf,11,4),np.float32);HP=np.zeros((nf,3),np.float32)
for f in range(nf):
  tm=min(dur,f/30)
  for q,jn in enumerate(JN):
    Mw=fworld(byn[MAP[jn]],tm);R=Mw[:3,:3]/np.linalg.norm(Mw[:3,:3],axis=0);Q[f,q]=m2q(R@bindR[jn].T)
    if jn=='hips':HP[f]=(Mw[:3,3]-hr)*SCf
  for q in range(11):
    if f and np.dot(Q[f,q],Q[f-1,q])<0:Q[f,q]=-Q[f,q]
print('travel',(HP[-1]-HP[0]).round(3))
lin=np.linspace(0,1,nf)
for k in(0,2):HP[:,k]-=HP[0,k]+(HP[-1,k]-HP[0,k])*lin;HP[:,k]-=HP[:,k].mean()
print('hips dy',HP[:,1].min(),HP[:,1].max())
CLIP=sys.argv[2] if len(sys.argv)>2 else 'Walking'
def qm(q):return q2m(q)
def pitch(Qs,ref='/tmp/chra_bak.js'):
  out=[]
  for f in range(len(Qs)):
    up=(qm(Qs[f,1])@bindR['torso'])[:,1];out.append(np.degrees(np.arctan2(up[2],up[1])))
  return np.mean(out)
import re as _re
_s=open('/tmp/chra_bak.js').read();_b=base64.b64decode(_re.search(r'"([^"]+)"',_s).group(1));_n=struct.unpack('<I',_b[:4])[0];_h=json.loads(_b[4:4+_n]);_c=_h['clips'].get(CLIP)
if _c is None:_c=_h['clips']['Running']
QO=np.frombuffer(_b[4+_n:],np.float32,_c['nf']*44,_c['Q']).reshape(-1,11,4)
po,pn=pitch(QO),pitch(Q);print('torso pitch old',po,'new',pn)
th=np.radians(po-pn+(3 if CLIP=='Walking' else 0)) if CLIP in('Walking','Crouched_W') else 0.;cx,sx=np.cos(th),np.sin(th);RX=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
for f in range(nf):
  for q in range(7):Q[f,q]=m2q(RX@qm(Q[f,q]))
print('corrected',pitch(Q))
s=open('/home/claude/sim/chra.js').read();b=base64.b64decode(re.search(r'"([^"]+)"',s).group(1));n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);blob=bytearray(b[4+n:])
def add(x):
  while len(blob)%4:blob.append(0)
  o=len(blob);blob.extend(x);return o
print(list(h['clips']))
h['clips'][CLIP]={'nf':nf,'dur':float(dur),'Q':add(Q.tobytes()),'H':add(HP.tobytes())}
hj=json.dumps(h).encode()
while len(hj)%4:hj+=b' '
open('/home/claude/sim/chra.js','w').write('window.CHRA_B64="'+base64.b64encode(struct.pack('<I',len(hj))+hj+bytes(blob)).decode()+'";')
