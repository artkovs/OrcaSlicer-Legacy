"""Integration acceptance checks for a locally built Orca CLI. No printer connection."""
import argparse, csv, subprocess, tempfile
from pathlib import Path
from metrics import metrics
p=argparse.ArgumentParser()
p.add_argument('binary',type=Path);args=p.parse_args()
binary=args.binary.resolve();model=Path(__file__).with_name('coupon.stl').resolve()
with tempfile.TemporaryDirectory() as tmp:
    for algorithm in ('modern','legacy'):
        for mode in ('displacement','extrusion','combined'):
            for case in ('disabled','within','recover','impossible'):
                out=Path(tmp)/algorithm/mode/case;out.mkdir(parents=True)
                cmd=[binary,'--slice','1','--arrange','1','--wall-generator','arachne','--line-width','.6','--outer-wall-line-width','.6','--inner-wall-line-width','.6','--nozzle-diameter','.4','--layer-height','.2','--fuzzy-skin','external','--fuzzy-skin-mode',mode,'--fuzzy-skin-arachne-algorithm',algorithm,'--fuzzy-skin-point-distance','.3','--fuzzy-skin-thickness','.3','--layer-change-gcode','G92 E0','--outputdir',out,model]
                if case!='disabled':
                    cmd+=['--fuzzy-skin-enforce-width-limits','--fuzzy-skin-min-line-width',{'within':'.01','recover':'67.5%','impossible':'3.0'}[case]]
                proc=subprocess.run(cmd,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                if case=='impossible':
                    assert proc.returncode!=0 and 'outside the requested range' in proc.stdout,(cmd,proc.stdout)
                else:
                    assert proc.returncode==0,(cmd,proc.stdout)
                    metric=metrics(out/'plate_1.gcode')
                    if case=='recover':assert metric['min']>=.27-.0001,metric
                print(algorithm,mode,case,'PASS')
