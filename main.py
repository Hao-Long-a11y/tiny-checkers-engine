import json,os,sys,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
S=[[-1]*4 for _ in range(32)]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  x,y=r+a,f+b
  if 0<=x<8 and 0<=y<8:S[s][d]=x*4+(y-x%2)//2
J=[[S[S[s][d]][d] if S[s][d]+1 else -1 for d in range(4)] for s in range(32)]
D=[0,(0,1),(0,1,2,3),(2,3),(0,1,2,3)]
M=100000
BUD=8000
TT={}
HS=[0]*2048
KL=[0]*128
ND=0
CUR=1
P0=0
class AB(Exception):pass
def ev(b,sd):
 m=p=n=0
 for s,x in enumerate(b):
  if not x:continue
  n+=1
  r=s//4;f=(s%4)*2+r%2
  if x&1:
   v=100;rr=r if x==1 else 7-r;ff=f if x==1 else 7-f
   q=(0,0,2,4,7,11,16,0)[rr]
   if 2<=rr<=5 and 2<=ff<=5:q+=3
   if ff in(0,7):q-=1
   if rr==0:q+=8 if ff in(2,6) else 4 if ff==4 else 0
  else:
   v=130;q=3*(min(f,7-f)+min(r,7-r))-6
  if x<3:m+=v;p+=q
  else:m-=v;p-=q
 s=m+p+m*(24-n)//96
 return s if sd==0 else -s
def jmp(s,x,b,sd,pa,ca,out):
 an=0
 for d in D[x]:
  l=J[s][d]
  if l<0 or b[l]:continue
  t=S[s][d];q=b[t]
  if not q or (q-1)//2==sd:continue
  an=1;b[t]=0
  if x&1 and (l>27 if sd==0 else l<4):out.append((pa+(l,),ca+(t,),1))
  else:jmp(l,x,b,sd,pa+(l,),ca+(t,),out)
  b[t]=q
 if not an and ca:out.append((pa,ca,0))
def gen(b,sd):
 cp=[]
 for s,x in enumerate(b):
  if x and (x-1)//2==sd:
   b[s]=0;jmp(s,x,b,sd,(s,),(),cp);b[s]=x
 if cp:return cp,1
 q=[]
 for s,x in enumerate(b):
  if x and (x-1)//2==sd:
   for d in D[x]:
    t=S[s][d]
    if t>=0 and not b[t]:
     q.append(((s,t),(),1 if x&1 and (t>27 if sd==0 else t<4) else 0))
 return q,0
def do(b,mv):
 pa,ca,cr=mv;p=b[pa[0]];tk=[b[c] for c in ca]
 for c in ca:b[c]=0
 b[pa[0]]=0
 b[pa[-1]]=2 if cr and p==1 else 4 if cr else p
 return p,tk
def un(b,mv,sv):
 pa,ca,cr=mv;p,tk=sv
 b[pa[-1]]=0;b[pa[0]]=p
 for c,t in zip(ca,tk):b[c]=t
def okey(b,sd,ply,mv,ttm):
 pa,ca,cr=mv;k=pa[0]*32+pa[-1]
 if mv==ttm:return 999999
 if ca:return 10000+100*len(ca)+10*sum(not b[c]&1 for c in ca)+5*cr
 if k==KL[ply*2]:return 5000
 if k==KL[ply*2+1]:return 4000
 return HS[sd*1024+k]
def sr(b,sd,dep,al,be,ply,q):
 global ND
 ND+=1
 if ND>BUD and CUR>1:raise AB
 if q>=40 or P0+ply>=400:return 0
 mv,cp=gen(b,sd)
 if not mv:return -M+ply
 if dep<=0 and not cp:return ev(b,sd)
 k=(bytes(b),sd,q);e=TT.get(k);ttm=None
 if e and e[0]>=dep:
  sc,fl,mo=e[1],e[2],e[3];ttm=mo
  if fl==0:return sc
  if fl==1 and sc>=be:return sc
  if fl==2 and sc<=al:return sc
 mv.sort(key=lambda m:-okey(b,sd,ply,m,ttm))
 a0=al;best=-M-1;bm=mv[0]
 for m in mv:
  sv=do(b,m)
  sc=-sr(b,1-sd,dep-1,-be,-al,ply+1,0 if m[1] else q+1)
  un(b,m,sv)
  if sc>best:best=sc;bm=m
  if sc>al:al=sc
  if al>=be:
   pa,ca,cr=m
   if not ca and not cr:
    k=pa[0]*32+pa[-1]
    if KL[ply*2]!=k:
     KL[ply*2+1]=KL[ply*2];KL[ply*2]=k
    HS[sd*1024+k]+=dep*dep+1
   break
 if abs(best)<M-200:
  TT[k]=(dep,best,2 if best<=a0 else 1 if best>=be else 0,bm)
 return best
def think(b,sd,q0,p0):
 global ND,CUR,P0
 P0=p0
 mv,_=gen(b,sd)
 if not mv:return None
 if len(mv)==1:return mv[0]
 ND=0;order=mv[:];best=mv[0]
 for d in range(1,13):
  CUR=d
  try:
   sc=[];al=-M-1
   for m in order:
    sv=do(b,m)
    s=-sr(b,1-sd,d-1,-M-1,-al,1,0 if m[1] else q0+1)
    un(b,m,sv)
    sc.append((s,m))
    if s>al:al=s
   sc.sort(key=lambda t:-t[0])
   order=[m for _,m in sc];best=order[0]
   if sc[0][0]>M-200:break
  except AB:
   break
 return best
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except Exception as e:
  sys.exit(f"{p} {e}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split();b=[0]*32
  for i,c in enumerate(f[0]):b[i]="bBwW".find(c)+1
  mv=think(b,0 if f[1]=='b' else 1,int(f[2]),g["plies"])
  t=''.join(F[(s%4)*2+(s//4)%2]+str(s//4+1) for s in mv[0]) if mv else g["legal_moves"][0]
  if t not in g["legal_moves"]:t=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":t})
