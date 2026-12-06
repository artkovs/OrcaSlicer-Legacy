"""Generate a closed tapered wall with thickness varying from 0.45 to 3 mm."""
from pathlib import Path
import struct
points = [(0.,0.),(40.,0.),(40.,3.),(0.,0.45)]
v=[(x,y,z) for z in (0.,3.) for x,y in points]
tri=[(0,2,1),(0,3,2),(4,5,6),(4,6,7)]
for i in range(4):
    j=(i+1)%4
    tri.extend([(i,j,j+4),(i,j+4,i+4)])
with Path(__file__).with_name('coupon.stl').open('wb') as f:
    f.write(bytes(80)+struct.pack('<I',len(tri)))
    for a,b,c in tri:
        f.write(struct.pack('<12fH',0,0,0,*v[a],*v[b],*v[c],0))
