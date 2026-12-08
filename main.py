import os,json,urllib.request
N=32
XY=[((i%4)*2+(i//4)%2,i//4) for i in range(N)];AT={(x,y):i for i,(x,y) in enumerate(XY)}
S=[[] for _ in XY];J=[[] for _ in XY];MID=[[-1]*N for _ in XY]
for i,(x,y) in enumerate(XY):
 for dx in (-1,1):
  for dy in (-1,1):
   a=AT.get((x+dx,y+dy),-1);z=AT.get((x+2*dx,y+2*dy),-1)
   if a>=0:S[i].append((a,dx,dy))
   if z>=0:J[i].append((z,a,dx,dy));MID[i][z]=a
V={'.':0,'b':1,'B':2,'w':-1,'W':-2}
ADV=[0,4,8,14,22,32,44,58];CF=[0,1,2,3,3,2,1,0]
PST=[[0]*32 for _ in range(5)]
for i,(x,y) in enumerate(XY):
 c=max(0,int((3-abs(x-3.5)-abs(y-3.5))*4));m=100+ADV[y]+CF[x]+(8 if y==0 else 0);k=300+c
 PST[1][i]=m;PST[2][i]=k;PST[3][31-i]=-m;PST[4][31-i]=-k
def moves(b,side):
 sg=1 if side=='b' else -1;caps=[];J0=J;XY0=XY
 def rec(q,piece,path):
  found=False
  for z,m,dx,dy in J0[q]:
   if not b[z] and b[m]*sg<0 and (abs(piece)==2 or dy==sg):
    found=True;oq,om=b[q],b[m];b[q]=b[m]=0
    crown=abs(piece)==1 and XY0[z][1]==(7 if sg>0 else 0);b[z]=sg*(2 if crown else abs(piece));path.append(z)
    if crown:caps.append(path[:])
    else:rec(z,b[z],path)
    path.pop();b[z]=0;b[q]=oq;b[m]=om
  if not found and len(path)>1:caps.append(path[:])
 for i,p in enumerate(b):
  if p*sg>0:rec(i,p,[i])
 if caps:return caps
 out=[]
 for i,p in enumerate(b):
  if p*sg>0:
   for z,dx,dy in S[i]:
    if not b[z] and (abs(p)==2 or dy==sg):out.append([i,z])
 return out
def fmt(m):return ''.join(chr(97+XY[i][0])+str(XY[i][1]+1) for i in m)
def parse(s):return [V[c] for c in s[:32]]
def ev(b):return sum(PST[p if p>0 else 2-p][i] for i,p in enumerate(b) if p)
def order(p,m,tm,ks=()):
 a=MID[m[0]][m[1]];v=abs(p[a]) if a>=0 else 0
 return m!=tm,-v-9 if a>=0 else(-1 if m in ks else 0),m
def apply(p,m):
 q=p[:];pc=p[m[0]];q[m[0]]=0
 for a,z in zip(m,m[1:]):
  v=MID[a][z]
  if v>=0:q[v]=0
 e=m[-1];q[e]=(2 if pc>0 else -2) if abs(pc)==1 and XY[e][1]==(7 if pc>0 else 0) else pc
 return q
def choose(b,side):
 global LAST_NODES
 ms=moves(b,side)
 if len(ms)<2:return fmt(ms[0]) if ms else ''
 bud=14000 if sum(bool(x) for x in b)<=10 else 7000;tt={};ks=[[None,None] for _ in range(32)];nn=0;rb=ms[0];inf=10**7
 def neg(p,sd,d,a,be,ext):
  nonlocal nn
  nn+=1
  if nn>bud:raise OverflowError
  key=(tuple(p),sd,d,ext);oa,ob=a,be;old=tt.get(key);tm=old[3] if old else None
  if old and old[0]>=d:
   val,flag=old[1:3]
   if flag==0 or flag==1 and val>=be or flag==-1 and val<=a:return val
  mm=moves(p,sd)
  if not mm:return -100000+d
  cap=MID[mm[0][0]][mm[0][1]]>=0
  if d<=0 and (not cap or ext<=0):return ev(p)*(1 if sd=='b' else -1)
  if d<=0:d=1;ext-=1
  mm.sort(key=lambda m:order(p,m,tm,ks[d]));bs=-inf
  for n,m in enumerate(mm):
   q=apply(p,m);nxt='w' if sd=='b' else 'b'
   v=-neg(q,nxt,d-1,-be,-a,ext) if n==0 else -neg(q,nxt,d-1,-a-1,-a,ext)
   if n and v>a and v<be:v=-neg(q,nxt,d-1,-be,-a,ext)
   if v>bs:bs,bm=v,m
   if v>a:a=v
   if v>=be:
    if MID[m[0]][m[1]]<0:
     k=ks[d]
     if m!=k[0]:k[1]=k[0];k[0]=m
    break
  flag=-1 if bs<=oa else 1 if bs>=ob else 0;tt[key]=(d,bs,flag,bm)
  return bs
 for depth in range(1,30):
  bs=-inf;bm=rb
  for m in sorted(ms,key=lambda m:order(b,m,rb)):
   try:v=-neg(apply(b,m),'w' if side=='b' else 'b',depth-1,-inf,-bs,6)
   except OverflowError:break
   if v>bs:bs,bm=v,m
  else:rb=bm;continue
  break
 LAST_NODES=nn;return fmt(rb)
def post(url,data):
 req=urllib.request.Request(url,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req) as r:return json.loads(r.read())
def run():
 base=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
 while True:
  a=post(base+'/game',{})
  while a.get('status')=='your_move':
   s=a.get('position',a.get('board',''));b=parse(s);side=s[33] if len(s)>33 else a.get('turn','b')
   own=[fmt(m) for m in moves(b,side)];legal=a.get('legal_moves',own);pick=choose(b,side)
   if pick not in legal:pick=next((x for x in own if x in legal),legal[0])
   a=post(base+'/move',{'game':a.get('game',a.get('game_id')),'move':pick})
  if a.get('status')=='done':return
if __name__=='__main__':run()
