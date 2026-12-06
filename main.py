import json,os,sys,urllib.request
E=os.environ["MAKEFUN_ENV_URL"]
RC=[(i//4,(i%4)*2+(i//4)%2) for i in range(32)]
IX={c:i for i,c in enumerate(RC)}
SQ=[chr(97+f)+str(r+1) for r,f in RC]
JP=[];ST=[]
for r,f in RC:
 j=[];s=[]
 for dr,df in ((-1,-1),(-1,1),(1,-1),(1,1)):
  a=IX.get((r+dr,f+df));s.append(a)
  b=IX.get((r+2*dr,f+2*df)) if a is not None else None
  j.append((a,b))
 JP.append(j);ST.append(s)
def dirs(p,sd):
 return range(4) if abs(p)==2 else (2,3) if sd>0 else (0,1)
def dfs(b,i,p,sd,path,out):
 ext=False
 for d in dirs(p,sd):
  a,l=JP[i][d]
  if a is None or l is None:continue
  v=b[a]
  if v*sd<0 and not b[l]:
   ext=True;b[i]=0;b[a]=0
   pr=abs(p)==1 and l//4==(7 if sd>0 else 0)
   np=sd*2 if pr else p
   b[l]=np;path.append(l)
   if pr:out.append(tuple(path))
   else:dfs(b,l,np,sd,path,out)
   path.pop();b[i]=p;b[a]=v;b[l]=0
 if not ext and len(path)>1:out.append(tuple(path))
def gen(b,sd):
 out=[]
 for i,p in enumerate(b):
  if p*sd>0:dfs(b,i,p,sd,[i],out)
 if out:return out,True
 mv=[]
 for i,p in enumerate(b):
  if p*sd>0:
   for d in dirs(p,sd):
    a=ST[i][d]
    if a is not None and not b[a]:mv.append((i,a))
 return mv,False
def apply(b,m,sd):
 nb=b[:];p=nb[m[0]];nb[m[0]]=0;cap=False
 for x,y in zip(m,m[1:]):
  if abs(RC[y][0]-RC[x][0])==2:
   mid=IX[((RC[x][0]+RC[y][0])//2,(RC[x][1]+RC[y][1])//2)]
   nb[mid]=0;cap=True
 if abs(p)==1 and m[-1]//4==(7 if sd>0 else 0):p=sd*2
 nb[m[-1]]=p
 return nb,cap
def ev(b):
 s=0;nb=0;nw=0
 for i,p in enumerate(b):
  if not p:continue
  r,f=RC[i]
  if abs(p)==2:
   v=175+int(14-3*abs(r-3.5)-3*abs(f-3.5))
  else:
   rr=r if p>0 else 7-r
   v=100+rr*7+(6 if f in(3,4) else 3 if f in(2,5) else 0)+(9 if rr==0 else 0)+(14 if rr==6 else 0)
  if p>0:s+=v;nb+=1
  else:s-=v;nw+=1
 d=nb-nw
 if nb and nw:s+=d*(24-nb-nw)*2
 return s
TT={};ND=[0];LIM=7000
class Abort(Exception):pass
def key(b,sd):return(bytes((x+2) for x in b),sd)
def mscore(b,m,sd):
 s=0
 for x,y in zip(m,m[1:]):
  if abs(RC[y][0]-RC[x][0])==2:
   mid=IX[((RC[x][0]+RC[y][0])//2,(RC[x][1]+RC[y][1])//2)]
   s+=300 if abs(b[mid])==2 else 200
 if abs(b[m[0]])==1 and m[-1]//4==(7 if sd>0 else 0):s+=90
 return s
def search(b,sd,dep,a,be,ply,nc):
 ND[0]+=1
 if ND[0]>LIM:raise Abort
 if nc>=40:return 0
 k=key(b,sd);hit=TT.get(k)
 if hit and hit[0]>=dep and dep>0:
  v,fl=hit[1],hit[2]
  if fl==0:return v
  if fl==1:a=max(a,v)
  else:be=min(be,v)
  if a>=be:return v
 mv,cap=gen(b,sd)
 if not mv:return -100000+ply
 if dep<=0 and not cap:return ev(b)*sd
 if dep<-8:return ev(b)*sd
 mv.sort(key=lambda m:-mscore(b,m,sd))
 best=-10**9;oa=a
 for m in mv:
  nb,c2=apply(b,m,sd)
  v=-search(nb,-sd,dep-1,-be,-a,ply+1,0 if c2 else nc+1)
  if v>best:best=v
  if v>a:a=v
  if a>=be:break
 if dep>0:TT[k]=(dep,best,0 if oa<best<be else 1 if best>oa else 2)
 return best
def choose(b,sd,nc):
 mv,cap=gen(b,sd)
 if len(mv)==1:return mv[0]
 TT.clear();best=mv[0]
 for dep in range(1,20):
  ND[0]=0;bm=best;bv=-10**9;a=-10**9
  try:
   mv.sort(key=lambda m:-mscore(b,m,sd))
   for m in mv:
    nb,c2=apply(b,m,sd)
    v=-search(nb,-sd,dep-1,-10**9,-a,1,0 if c2 else nc+1)
    if v>bv:bv=v;bm=m
    if v>a:a=v
  except Abort:break
  best=bm
  if bv>90000:break
 return best
def post(p,body):
 q=urllib.request.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
MP={".":0,"b":1,"B":2,"w":-1,"W":-2}
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split();b=[MP[c] for c in f[0]];sd=1 if f[1]=="b" else -1
  legal={tuple(SQ.index(m[i:i+2]) for i in range(0,len(m),2)):m for m in g["legal_moves"]}
  mv=choose(b,sd,int(f[2]))
  g=post("/move",{"game":g["game"],"move":legal.get(mv,g["legal_moves"][0])})
