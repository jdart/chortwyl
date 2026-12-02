"""Exact rational classification of a triangle-pair intersection.

Coordinates are converted from their saved binary floating values without
rounding. Shared vertices and shared edges are permitted; any additional
intersection is reported. This classifier does not mutate the mesh.
"""
from fractions import Fraction as F

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def unique(xs):return list(dict.fromkeys(xs))
def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def allowed(points,shared):
 if not points:return True
 if len(shared)==1:return all(p==shared[0] for p in points)
 if len(shared)==2:
  a,b=shared;d=sub(b,a);axis=max(range(len(a)),key=lambda i:abs(d[i]))
  if not d[axis]:return all(p==a for p in points)
  return all(F(0)<=((p[axis]-a[axis])/d[axis])<=F(1) and p==mix(a,b,(p[axis]-a[axis])/d[axis]) for p in points)
 return False

def clip(poly,tri):
 sense=1 if orient(*tri)>0 else -1
 for a,b in zip(tri,tri[1:]+tri[:1]):
  if not poly:break
  result=[]
  for p,q in zip(poly,poly[1:]+poly[:1]):
   dp=sense*orient(a,b,p);dq=sense*orient(a,b,q)
   if dp>=0:result.append(p)
   if (dp<0<=dq) or (dq<0<=dp):result.append(mix(p,q,dp/(dp-dq)))
  poly=unique(result)
 return poly

def plane_slice(tri,dist):
 points=[p for p,d in zip(tri,dist) if d==0]
 for i,j in [(0,1),(1,2),(2,0)]:
  if dist[i]*dist[j]<0:points.append(mix(tri[i],tri[j],dist[i]/(dist[i]-dist[j])))
 return unique(points)

def classify(first,second):
 a=[tuple(F(float(x)) for x in p) for p in first];b=[tuple(F(float(x)) for x in p) for p in second];shared=list(set(a)&set(b))
 if len(shared)==3:return 'duplicate'
 na=cross(sub(a[1],a[0]),sub(a[2],a[0]));nb=cross(sub(b[1],b[0]),sub(b[2],b[0]))
 if not any(na) or not any(nb):return 'degenerate'
 da=[dot(nb,sub(p,b[0])) for p in a];db=[dot(na,sub(p,a[0])) for p in b]
 if all(d>0 for d in da) or all(d<0 for d in da) or all(d>0 for d in db) or all(d<0 for d in db):return 'disjoint'
 if not any(da) and not any(db):
  drop=max(range(3),key=lambda i:abs(na[i]));project=lambda p:tuple(p[i] for i in range(3) if i!=drop)
  aa=[project(p) for p in a];bb=[project(p) for p in b];intersection=clip(aa,bb)
  if len(intersection)>2:
   area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(intersection,intersection[1:]+intersection[:1]))
   if area:return 'coplanar_overlap'
  return 'allowed_contact' if allowed(intersection,[project(p) for p in shared]) else 'coplanar_contact'
 sa=plane_slice(a,da);sb=plane_slice(b,db)
 if not sa or not sb:return 'disjoint'
 axis=max(range(3),key=lambda i:max(p[i] for p in sa+sb)-min(p[i] for p in sa+sb));sa.sort(key=lambda p:p[axis]);sb.sort(key=lambda p:p[axis]);lo=max(sa[0][axis],sb[0][axis]);hi=min(sa[-1][axis],sb[-1][axis])
 if lo>hi:return 'disjoint'
 base=sa if sa[-1][axis]!=sa[0][axis] else sb
 if base[-1][axis]==base[0][axis]:points=[base[0]]
 else:points=[mix(base[0],base[-1],(t-base[0][axis])/(base[-1][axis]-base[0][axis])) for t in unique([lo,hi])]
 return 'allowed_contact' if allowed(points,shared) else 'intersection'
