"""Descriptive audit of existing numeric scores. No prediction, fitting or ranked output."""
from collections import Counter,defaultdict
from decimal import Decimal,InvalidOperation
from functools import lru_cache
from math import fsum
from pathlib import Path
import csv,json,hashlib
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def emit(p,rows,keys=None):
 with open(p,'x',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys or list(rows[0]));w.writeheader();w.writerows(rows)
def loadcsv(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def score(x):
 if x is None or str(x).strip().lower() in ('','na','null','none','nan','n/a'):return None
 try:v=Decimal(str(x).strip())
 except InvalidOperation:raise ValueError('invalid numeric text')
 return v if v.is_finite() else None
def avg(x):
 x=list(x);return fsum(x)/len(x) if x else None
@lru_cache(None)
def H(n):return fsum(1/i for i in range(1,n+1))
fields=['ap','auc','prevalence','strict','ties','d_prevalence','d_strict','d_ties','reference_span','strict_minus_ties']
def stat(items):
 """Input is a list of (binary label, Decimal score). Equal values enter as one block."""
 bins=defaultdict(lambda:[0,0]);n=m=0
 for y,v in items:
  need(y in (0,1) and v is not None,'invalid score or label')
  bins[v][y]+=1;n+=1;m+=y
 groups=[bins[k] for k in sorted(bins,reverse=True)];sizes=[a+b for a,b in groups]
 out=dict(n=n,positive=m,negative=n-m,distinct=len(bins),largest_tie=max(sizes,default=0),tied_items=sum(k for k in sizes if k>1),all_tied=int(len(bins)==1),blocks=' '.join(map(str,sizes)),status='ok' if 0<m<n else ('single_class' if n else 'empty'))
 if not 0<m<n:return dict(out,**{k:None for k in fields})
 K=C=W=0;ap=[];terms=[]
 for neg,pos in groups:
  K+=neg+pos;W+=neg*(2*C+pos);C+=pos
  ap.append(pos*C/K);terms.append((pos+neg)/K)
 v=fsum(ap)/m;p=m/n;b=p+(1-p)*(H(n)-1)/(n-1);t=p+(1-p)*(fsum(terms)-1)/(n-1)
 need(p-1e-14<=t<=b+1e-14,'baseline bounds')
 return dict(out,ap=v,auc=W/(2*m*(n-m)),prevalence=p,strict=b,ties=t,d_prevalence=v-p,d_strict=v-b,d_ties=v-t,reference_span=b-p,strict_minus_ties=b-t)
