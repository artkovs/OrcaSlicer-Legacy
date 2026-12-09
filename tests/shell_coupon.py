"""Generate a closed ring, a round bore and a flared, fluted outer wall."""
import math, struct
from pathlib import Path
n=96
vertices=[]
for z in (0.,2.,4.):
    for inner in (False,True):
        for i in range(n):
            angle=2*math.pi*i/n
            r=5 if inner else 8+1.6*math.cos(5*angle)+max(0,z-2)*.75
            vertices.append((r*math.cos(angle),r*math.sin(angle),z))
tri=[]
def quad(a,b,c,d):
    tri.extend(((a,b,c),(a,c,d)))
for i in range(n):
    j=(i+1)%n
    for level in range(2):
        a=level*2*n
        quad(a+i,a+j,a+2*n+j,a+2*n+i)
        quad(a+n+j,a+n+i,a+3*n+i,a+3*n+j)
    quad(i,n+i,n+j,j)
    quad(4*n+i,4*n+j,5*n+j,5*n+i)
with Path(__file__).with_name('shell_coupon.stl').open('wb') as f:
    f.write(bytes(80)+struct.pack('<I',len(tri)))
    for a,b,c in tri:f.write(struct.pack('<12fH',0,0,0,*vertices[a],*vertices[b],*vertices[c],0))
