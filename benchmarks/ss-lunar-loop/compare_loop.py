"""External matched-anomaly control. Requires an already computed native result."""
import hashlib
import json
import math
from pathlib import Path
import sys

from diagnostics import main,require,stage
import check


def replay(path):
    import swisseph as swe
    raw = path.read_bytes()
    native = json.loads(raw)
    flags = swe.FLG_TRUEPOS | swe.FLG_MOSEPH | swe.FLG_NONUT

    def read(point):
        jd,mean,_,_ = point
        p,status = swe.calc_ut(float(jd),swe.MOON,flags)
        require(status>=0 and status & flags==flags and p[2]>0 and all(map(math.isfinite,p[:3])),
                'INVALID_SWISS',jd=str(jd),status=status)
        return complex(math.log(p[2]),math.radians((p[0]-float(mean)+180)%360-180))

    results = {}
    for year,ref in native['windows'].items():
        with stage('reference',year=year):
            row = check.measure(check.groups(int(year)),read,channel='swiss',profile='REPOSITORY')
            require(row['samples']==ref['samples'] and row['groups']==ref['groups'],'SCHEDULE')
            results[year] = row
    require(raw==path.read_bytes(),'NATIVE_CHANGED')
    return dict(native_sha256=hashlib.sha256(raw).hexdigest(),swiss=swe.version,
                backend='Moshier',windows=results)


if __name__=='__main__':
    main(lambda:replay(Path(sys.argv[1])))
