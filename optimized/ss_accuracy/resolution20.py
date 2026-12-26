"""SS-ACCURACY-20 additive opt-in source consistency endpoints."""
from .kinematics20 import longitude_motion,motion_class_context
from .events20 import phase_crossings,station_crossings,horizon_day,anchored_contacts,native_eclipse_candidates
from .observation20 import observation_holdout
PROFILE='SS_SOURCE_RULES_V20'
OPERATORS={f.__name__:f for f in (longitude_motion,motion_class_context,phase_crossings,station_crossings,horizon_day,anchored_contacts,native_eclipse_candidates,observation_holdout)}
