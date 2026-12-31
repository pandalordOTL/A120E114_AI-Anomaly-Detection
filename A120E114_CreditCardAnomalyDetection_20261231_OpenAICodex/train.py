import os,sys,csv,json
os.environ['OPENBLAS_NUM_THREADS']='2'
sys.path.insert(0,'.deps')
import numpy as np
from models import models,samplers
rng=np.random.default_rng(42)
D=np.loadtxt('../creditcard.csv',delimiter=',',skiprows=1,quotechar='"')
assert D.shape==(284807,31) and np.isfinite(D).all()
a,b=[rng.permutation(np.where(D[:,-1]==i)[0]) for i in range(2)]
test=D[np.r_[a[:56863],b[:98]]]
train=D[np.r_[a[56863:],b[98:]]]
m,s=train[:,:30].mean(0),train[:,:30].std(0)
X=(train[:,:30]-m)/s
T=(test[:,:30]-m)/s
Y=test[:,-1]
M=X[-394:]
def near(A):
 out=[]
 for j in range(0,len(M),16):
  q=M[j:j+16]
  dist=(q*q).sum(1)[:,None]+(A*A).sum(1)-2*q@A.T
  dist[np.arange(len(q)),len(A)-394+j+np.arange(len(q))]=np.inf
  out.extend(np.argpartition(dist,4)[:,:5])
 return np.array(out)
nn=near(M)
difficulty=(near(X)<len(X)-394).mean(1)
def sample(mode):
 if mode=='Original':return X
 i=rng.choice(394,len(X)-788,p=None if mode=='SMOTE' else difficulty/difficulty.sum())
 return np.vstack([X,M[i]+rng.random((len(i),1))*(M[nn[i,rng.integers(5,size=len(i))]]-M[i])])
def sig(z):return 1/(1+np.exp(-np.clip(z,-700,700)))
def fit(x,y):
 h=np.log(y.mean()/(1-y.mean()))
 w=np.zeros(31);w[-1]=h
 A=np.c_[x,np.ones(len(x))]
 for k in range(15):
  p=sig(A@w)
  step=np.linalg.solve((A.T*(p*(1-p)))@A+np.eye(31),A.T@(p-y)+w)
  def loss(u):
   z=A@u
   return (np.logaddexp(0,z)-y*z).sum()+u@u/2
  old=loss(w)
  while loss(w-step)>old and np.linalg.norm(step)>1e-8:step*=.5
  w-=step
  if np.linalg.norm(step)<1e-7:break
 yield sig(T@w[:-1]+w[-1])
 mu=[x[y==i].mean(0) for i in (0,1)]
 C=[np.cov(x[y==i].T) for i in (0,1)]
 pooled=np.average(C,axis=0,weights=[1-y.mean(),y.mean()])
 for covs in [[np.diag(c.diagonal()) for c in C],[pooled]*2,[.99*c+.01*np.eye(30) for c in C]]:
  z=[-.5*(np.linalg.slogdet(c)[1]+((T-u)@np.linalg.inv(c)*(T-u)).sum(1)) for u,c in zip(mu,covs)]
  yield sig(h+z[1]-z[0])
 cuts=np.percentile(x,[.05,.1,.2,.5,1,2,5,10,20,35,50,65,80,90,95,98,99,99.5,99.8,99.9,99.95],axis=0)
 B=np.array([np.searchsorted(c,v) for c,v in zip(cuts.T,np.vstack([x,T]).T)],dtype=np.uint8)
 ids=np.arange(len(y)); allids=np.arange(B.shape[1])
 def tree(i,j,d,kind,g,v,out):
  G,V=g[i].sum(),v[i].sum()
  out[j]=G/(V+(.5 if kind=='grad' else 1e-20))
  if d==0 or len(i)<10 or (kind!='grad' and (G==0 or G==V)):return
  best=(-1,None,None)
  for f in rng.choice(30,5 if kind in ('rf','extra') else 30,replace=False):
   bins=B[f,i]
   l=np.bincount(bins,g[i],22).cumsum()[:-1]
   r=np.bincount(bins,v[i],22).cumsum()[:-1]
   gain=l*l/(r+1e-12)+(G-l)**2/(np.maximum(V-r,0)+1e-12)
   gain[(r<1e-10)|(V-r<1e-10)]=-1
   t=rng.integers(21) if kind=='extra' else gain.argmax()
   if gain[t]>best[0]:best=gain[t],f,t
  _,f,t=best
  if f is None:return
  u=B[f,i]<=t; q=B[f,j]<=t
  tree(i[u],j[q],d-1,kind,g,v,out)
  tree(i[~u],j[~q],d-1,kind,g,v,out)
 ones=np.ones(len(y));out=np.empty(len(allids))
 for kind,n in [('dt',1),('rf',24),('extra',24),('ada',24),('grad',40),('bag',12)]:
  score=np.zeros(len(out));weights=ones/len(y)
  if kind=='grad':score+=h
  for k in range(n):
   if kind=='ada':
    tree(ids,allids,1,kind,y*weights,weights,out)
    wrong=(out[:len(y)]>=.5)!=y
    e=np.clip(weights[wrong].sum(),1e-10,.5)
    alpha=np.log((1-e)/e)
    score+=alpha*np.where(out>=.5,1,-1)
    weights[wrong]*=np.exp(alpha);weights/=weights.sum()
   elif kind=='grad':
    p=sig(score[:len(y)])
    tree(ids,allids,3,kind,y-p,p*(1-p),out)
    score+=.2*np.clip(out,-4,4)
   else:
    i=rng.choice(ids,len(ids)) if kind in ('rf','bag') else ids
    tree(i,allids,8,kind,y,ones,out)
    score+=out/n
  yield (sig(score) if kind in ('ada','grad') else score)[len(y):]
rows=[]
for mode in samplers:
 x=sample(mode);y=np.arange(len(x))>=len(X)-394
 for (expr,_),p in zip(models,fit(x,y)):
  assert np.isfinite(p).all()
  order=np.argsort(-p);end=np.r_[np.diff(p[order])!=0,True]
  hits=Y[order].cumsum()[end]
  ap=np.sum(np.diff(np.r_[0,hits])*hits/np.arange(1,len(p)+1)[end])/98
  tp=int(Y[p>=.5].sum());fp=int((p>=.5).sum())-tp
  row=[expr.split('(')[0],mode,tp,fp,98-tp,56863-fp,*map(lambda z:round(z,6),[tp/max(1,tp+fp),tp/98,2*tp/(98+tp+fp),ap])]
  print(row,flush=True);rows.append(row)
  with open('results.csv','w',newline='') as f:
   csv.writer(f).writerows([['Model','Group','TP','FP','FN','TN','Precision','Recall','F1','AP']]+rows)
