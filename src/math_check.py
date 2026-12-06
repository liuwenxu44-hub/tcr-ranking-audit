"""Exact checks for the expectation of grouped, unweighted average precision.
Only abstract positions and binary indicators are enumerated. No external file is read."""
from fractions import Fraction as F
from itertools import combinations,accumulate
from math import comb
import json
def H(n): return sum(F(1,k) for k in range(1,n+1))
def expectation(widths,p):
 n=sum(widths);assert n>1 and 0<p<n and all(x>0 for x in widths)
 s=sum(F(b,k) for b,k in zip(widths,accumulate(widths)))
 return F(p,n)+F(n-p,n*(n-1))*(s-1)
def actual(bits,widths):
 # Direct non-interpolated area. Only boundaries of tied blocks give thresholds.
 k=h=0; area=0
 for b in widths:
  y=sum(bits[k:k+b]);h+=y;k+=b;area+=F(y*h,k)
 return area/sum(bits)
def patterns(n):
 for mask in range(1<<(n-1)):
  k=[0]+[i for i in range(1,n) if mask>>(i-1)&1]+[n]
  yield tuple(y-x for x,y in zip(k,k[1:]))
def run():
 total=alloc=shapes=0;rows=[]
 for n in range(2,10):
  t=v=0
  for w in patterns(n):
   shapes+=1
   for p in range(1,n):
    vals=[]
    for pos in combinations(range(n),p):
     y=tuple(int(i in pos) for i in range(n));vals.append(actual(y,w))
    assert len(vals)==comb(n,p)
    a=sum(vals)/len(vals);b=expectation(w,p)
    lo=F(p,n);hi=H(n)/n+F(p-1,n*(n-1))*(n-H(n))
    assert a==b and lo<=a<=hi and ((a==lo)==(len(w)==1)) and ((a==hi)==(len(w)==n))
    t+=1;v+=len(vals)
  rows.append([n,2**(n-1),t,v]);total+=t;alloc+=v
 examples=[('4, 2; [4]',expectation([4],2)),('4, 2; [1,3]',expectation([1,3],2)),('4, 2; [3,1]',expectation([3,1],2)),('4, 2; [1,1,1,1]',expectation([1]*4,2))]
 return dict(n_by_counts=rows,shapes=shapes,cases=total,allocations=alloc,exact_failures=0,examples=[dict(case=k,value=float(v),exact=str(v)) for k,v in examples])
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
