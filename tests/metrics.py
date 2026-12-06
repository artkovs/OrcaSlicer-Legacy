"""Metrics for these single-tool planar, relative-E, absolute-XY coupon files."""
import csv,math,re,sys
from pathlib import Path
from statistics import median
def metrics(path):
    x=y=0.; width=h=0.; layer=0; role=''; data=[]; time=''; filament_mm=None; deposited_model=0.
    for line in path.read_text().splitlines():
        if line.startswith('; filament used [mm] = '): filament_mm=float(line.split(' = ')[1])
        if line.startswith('; estimated printing time (normal mode)'): time=line.split(' = ')[-1]
        if line.startswith(';LAYER_CHANGE'): layer+=1
        if line.startswith(';WIDTH:'): width=float(line[7:])
        if line.startswith(';HEIGHT:'): h=float(line[8:])
        if line.startswith(';TYPE:'): role=line[6:]
        s=line.partition(';')[0].split()
        if not s: continue
        if s[0] in ('M82','G91','G2','G3'): raise ValueError(s)
        if s[0] not in ('G1','G0'): continue
        v={p[0]:float(p[1:]) for p in s[1:] if p[0] in 'EXY'}
        xx,yy=v.get('X',x),v.get('Y',y)
        length=math.hypot(xx-x,yy-y); x,y=xx,yy
        if layer and role not in ('Custom','Skirt','Brim','Wipe tower') and length>0 and v.get('E',0)>0:
            deposited_model+=v['E']*math.pi*(1.75/2)**2
        if layer<=1 or role!='Outer wall' or length==0 or v.get('E',0)<=0: continue
        volume=v['E']*math.pi*(1.75/2)**2
        eff=volume/(length*h)+h*(1-math.pi/4)
        data.append((width,length,volume,eff))
    L=sum(r[1] for r in data)
    def weighted(i):return sum(r[i]*r[1] for r in data)/L
    def pct(pred):return 100*sum(r[1] for r in data if pred(r))/L
    d={k:v for k,v in zip(('suite','release','nozzle','height','mode'),path.parts[-6:-1])}
    d.update(n=len(data),min=min(r[0] for r in data),max=max(r[0] for r in data),mean=weighted(0),mean_E=weighted(3),below_pct=pct(lambda r:r[0]<.27),below_E_pct=pct(lambda r:r[3]<.27),within_002_pct=pct(lambda r:abs(r[0]-r[3])<=.02),length_mm=L,volume_mm3=sum(r[2] for r in data),whole_time=time,model_volume_mm3=deposited_model,model_mass_g_at_1_27=deposited_model*1.27/1000,whole_filament_mm=filament_mm)
    for lo,hi in zip((0,.15,.27,.4,.6,.8,1.),(.15,.27,.4,.6,.8,1.,float('inf'))): d[f'length_pct_{lo}_{hi}']=pct(lambda r:lo<=r[0]<hi)
    return d
if __name__=='__main__':
    rows=[metrics(p) for p in sorted(Path(sys.argv[1]).rglob('plate_1.gcode'))]
    w=csv.DictWriter(sys.stdout,fieldnames=rows[0]); w.writeheader();w.writerows(rows)
