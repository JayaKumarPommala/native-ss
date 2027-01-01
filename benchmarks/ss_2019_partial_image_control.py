"""Conditional control: image-derived Moon and hypothetical Sun–Moon phases.

This is not a complete measured initializer, uncertainty range, frame
certification, fitted model, or assertion that these phases were observed.
No Swiss state initializes SS. Observational and ephemeris comparisons must
be performed separately after producing these predictions.
"""
import datetime as dt
import json
import logging
import math
import sys
from ss_accuracy import observation_holdout as h, r94_workflows as r

logging.basicConfig(level=logging.DEBUG if '--debug' in sys.argv else logging.WARNING,
                    stream=sys.stderr)


def julian(iso):
    t = dt.datetime.fromisoformat(iso).replace(tzinfo=dt.timezone.utc)
    return str(2440587.5 + t.timestamp() / 86400)


# Zuluaga et al. image-derived geocentric J2000 Moon center; this plane
# projection is a declared trial, not an authenticated SS frame mapping.
ra = math.radians(8.16674 * 15)
dec = math.radians(20.43615)
eps = math.asin(1397 / 3438)
y = math.cos(dec) * math.sin(ra)
z = math.sin(dec)
beta_arcmin = math.degrees(math.asin(-y * math.sin(eps) + z * math.cos(eps))) * 60
anchor_time = julian('2019-01-21T04:41:38.090000')
windows = []
for date in ('2022-05-16', '2022-11-08', '2025-03-14', '2026-08-28'):
    day = dt.datetime.fromisoformat(date)
    windows.append({'id':date,'start':julian((day-dt.timedelta(days=2)).isoformat()),
                    'end':julian((day+dt.timedelta(days=2)).isoformat())})
outputs = {}
for phase in (179.5, 180.0, -179.5):
  for branch in ('ASCENDING', 'DESCENDING'):
    a = {'jd_nominal_ut':anchor_time,'moon_minus_sun_deg':phase,
         'moon_latitude_arcmin':beta_arcmin,'latitude_direction':branch,
         'source':'Zuluaga et al. image Moon; hypothetical phase and unverified trial frame',
         'input_kind':'SYNTHETIC'}
    metadata={'frame_convention':'trial SS 1397/3438 tilt applied to J2000 equator, not certified',
              'time_convention':'UTC used as source nominal JD; assumed',
              'uncertainty_description':'full covariance, phase and branch unknown; no propagation'}
    try:
        outputs[f'{phase}/{branch}']=h.predict_lunar_holdouts(r.AXIS,anchor=a,metadata=metadata,windows=windows)
    except Exception as e:
        outputs[f'{phase}/{branch}']={'status':'ERROR','exception':type(e).__name__,'message':str(e)}
print(json.dumps({'trial_latitude_arcmin':beta_arcmin,'anchor_jd':anchor_time,
                  'qualification':'Hypothetical phases and both branches are diagnostic choices, not measured inputs, an uncertainty interval, or an eclipse certification.',
                  'results':outputs},indent=2,default=str))
