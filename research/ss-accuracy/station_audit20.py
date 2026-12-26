"""Sub-day station comparison for all five star planets and both readings."""
import csv,json,sys
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from statistics import mean
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy import kinematics20 as k,events20 as e,planet_rules as p,ss_only as s
import independent_ss_reference as ref

def run():
    rows=[];summary=[]
    for w,ww in s.WITNESSES.items():
      for b in ('MERCURY','VENUS','MARS','JUPITER','SATURN'):
        @lru_cache(maxsize=4096)
        def at(t):
            tr=p.planet_trace(t,s.AXIS,b,ww,motion_radius='TRIJYA')
            vel,sigs=k.from_trace(tr,1)
            threshold=s.station_rule(b,tr['stages']['fourth_sighra']['argument_deg'])
            return (vel,tr['traditional_motion_arcmin_day'],k._cosine_motion(tr),-1 if threshold['state']=='RETROGRADE' else 1),sigs
        streams=[[] for _ in range(4)]
        grid=iter(e.grid(1872000,1872730,F(1,4)));a=next(grid)
        for z in grid:
            x,y=at(a)[0],at(z)[0]
            for j,(u,v) in enumerate(zip(x,y)):
                if e.sign(u)!=e.sign(v):
                    lo,hi,vl,vh=e._bracket(lambda t:at(t)[0][j],a,z,F(1,10**9))
                    direction=e.sign(v)
                    if not streams[j] or streams[j][-1][:2]!=(lo,hi):
                        changed=sorted(n for n in at(lo)[1] if at(lo)[1][n]!=at(hi)[1][n])
                        streams[j].append((lo,hi,direction,changed))
            a=z
        # Each source-method event is paired at most once, nearest same-direction candidate first.
        mappings=[]
        for stream in streams[1:]:
            pairs=sorted((abs((a+z-l-r)/2),i,j) for i,(a,z,d,_) in enumerate(streams[0]) for j,(l,r,v,_) in enumerate(stream) if d==v and abs((a+z-l-r)/2)<=30)
            assigned={};used=set()
            for _,i,j in pairs:
                if i not in assigned and j not in used:assigned[i]=j;used.add(j)
            mappings.append(assigned)
        for i,(a,z,d,changed) in enumerate(streams[0]):
            t=(a+z)/2;h=F(1,10**7)
            u,v=ref.velocity(a-2*h,b,ww,h),ref.velocity(z+2*h,b,ww,h)
            assert u*v<0,(w,b,t,u,v)
            row=dict(witness=w,body=b,day=float(t),direction='DIRECT' if d>0 else 'RETROGRADE',
                     transition='KNOT_SIGN_CHANGE' if changed else 'SMOOTH_ZERO_BRACKET',
                     changed_segments=';'.join(changed),independent_before_arcmin_day=float(u),independent_after_arcmin_day=float(v))
            for name,stream,mapping in zip(('trijya','ranganatha_cosine','commutation'),streams[1:],mappings):
                tt=(stream[mapping[i]][0]+stream[mapping[i]][1])/2 if i in mapping else None
                row[name+'_offset_days']=float(tt-t) if tt is not None else ''
            rows.append(row)
        summary.append(dict(witness=w,body=b,derivative_transitions=len(streams[0]),trijya_transitions=len(streams[1]),
            cosine_transitions=len(streams[2]),commutation_transitions=len(streams[3]),
            trijya_matched=len(mappings[0]),cosine_matched=len(mappings[1]),commutation_matched=len(mappings[2])))
        print(w,b,summary[-1],flush=True)
    for name,data in [('STATION_AUDIT_20.csv',rows),('STATION_COUNTS_20.csv',summary)]:
        with (ROOT/name).open('w',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");out.writeheader();out.writerows(data)
    names=('trijya','ranganatha_cosine','commutation')
    common=[x for x in rows if all(x[n+'_offset_days']!='' for n in names)]
    stats={}
    for name in names:
        a=[abs(x[name+'_offset_days']) for x in rows if x[name+'_offset_days']!='']
        c=[abs(x[name+'_offset_days']) for x in common]
        stats[name]=dict(matches=len(a),mean_absolute_offset_days=mean(a),max_absolute_offset_days=max(a),
                         common_mean_days=mean(c),common_max_days=max(c))
    summary=dict(transitions=len(rows),knot_sign_changes=sum(x['transition']=='KNOT_SIGN_CHANGE' for x in rows),
                 common_matches=len(common),methods=stats)
    (ROOT/'STATION_SUMMARY_20.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
