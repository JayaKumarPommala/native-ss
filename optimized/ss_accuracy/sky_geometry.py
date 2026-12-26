"""Earth-centred angular shells for SS birth observations.

Shell radii are illustrative, not physical orbital distances. Chapter VIII
dhruvaka/viksepa are interpreted as coordinates along a declination circle;
a literal spherical reconstruction is separate from observational evidence.
"""
from dataclasses import dataclass
import math
import numpy as np

from native_model import wrap
from . import ss_only, planet_rules, geometry_rules

PROFILE = "SS_SKY_GEOMETRY_V1"
RADII = {"earth": 1., "grahas": 2., "stars": 3.}
AYANA_LIMIT = 27.
GUARD = 1e-8


@dataclass(frozen=True)
class Direction:
    body: str
    longitude: float
    radius: float
    frame: str
    latitude: float | None
    latitude_radius: float | None
    latitude_basis: str
    observation_id: str
    longitude_basis: str = 'INPUT_LONGITUDE'


def options(value):
    if value is None or value is False:
        return None
    if value is True:
        value = {}
    if not isinstance(value, dict) or set(value)-{"nearest_count","source_trace"}:
        raise ValueError("geometry must be boolean or object with nearest_count and optional source_trace")
    n = value.get("nearest_count", 3)
    if type(n) is not int or not 1 <= n <= 35:
        raise ValueError("geometry nearest_count must be 1..35")
    trace=value.get("source_trace",False)
    if type(trace) is not bool:raise ValueError("geometry source_trace must be boolean")
    return {"nearest_count": n,"source_trace":trace}


def unit(longitude, latitude):
    l, b = np.broadcast_arrays(np.deg2rad(longitude), np.deg2rad(latitude))
    return np.stack((np.cos(l)*np.cos(b), np.sin(l)*np.cos(b), np.sin(b)), axis=-1)


def separation(u, v):
    return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(u, v), axis=-1),
                                np.sum(u*v, axis=-1)))


def to_equatorial(u, eps):
    x, y, z = np.moveaxis(u, -1, 0)
    e = math.radians(eps)
    return np.stack((x, y*math.cos(e)-z*math.sin(e),
                     y*math.sin(e)+z*math.cos(e)), axis=-1)


def to_ecliptic(u, eps):
    return to_equatorial(u, -eps)


def coordinates(u):
    x,y,z = np.moveaxis(u,-1,0)
    return np.rad2deg(np.arctan2(y,x))%360, np.rad2deg(np.arctan2(z,np.hypot(x,y)))


def catalogue():
    entries=ss_only.star_catalogue()
    return entries["junction_stars"]+entries["other_stars"]


def polar_star(row, ayana, eps):
    """Reconstruct source polar coordinates, not modern star astrometry.

    SS VIII.1-12,20-21, Burgess Fig.30 (VIII.1 discussion):
    polar longitude locates the ecliptic point on the star's declination
    circle; polar latitude is a signed declination difference.
    """
    polar = float(row["polar_longitude_deg"])
    beta = float(row["polar_latitude_deg"])
    # Same right ascension as the tropical ecliptic point at dhruvaka + aya.
    equator = to_equatorial(unit(polar+ayana, 0), eps)
    ra, delta = coordinates(equator)
    declination = float(delta)+beta
    if abs(declination)>90+GUARD:
        return None, declination
    eq = unit(float(ra), max(-90.,min(90.,declination)))
    return to_ecliptic(eq, eps), declination


def direction_from_constraints(constraints):
    """Select narrowest longitude per body/frame; never invent additional grahas."""
    from .birth_workflow import BODIES
    latitudes={}
    for c in constraints:
        if c.kind=="ecliptic_latitude":
            b=c.args[0]
            if b not in latitudes or c.radius<latitudes[b].radius:
                latitudes[b]=c
    selected={}
    for c in constraints:
        if c.kind in ("longitude","rasi","nakshatra") and c.args[0] in BODIES:
            key=c.args
            if key not in selected or c.radius<selected[key].radius:
                selected[key]=c
    out=[]
    for (b,f),c in selected.items():
        if b in latitudes:
            lc=latitudes[b]
            lat,rad,basis=lc.center,lc.radius,"INPUT"
        elif b=="Sun":
            lat,rad,basis=0.,0.,"SS_SOLAR_ECLIPTIC_PLANE"
        elif b=="Moon":
            lat,rad,basis=None,float(planet_rules.BETA["MOON"])/60,"SS_MODEL_LATITUDE_ENVELOPE"
        elif b in ("Rahu","Ketu"):
            lat,rad,basis=0.,0.,"SS_NODE_DIRECTION_NOT_PHYSICAL_DISC"
        else:
            lat,rad,basis=None,None,"UNKNOWN"
        out.append(Direction(b,c.center,c.radius,f,lat,rad,basis,c.id,
                             "INPUT_LONGITUDE" if c.kind=="longitude" else "INPUT_SECTOR"))
    return out


def groups(directions):
    fs={}
    for d in directions:
        fs.setdefault(d.frame,[]).append(d)
    return {f:sorted(ds,key=lambda d:(d.longitude,d.body)) for f,ds in fs.items()}


def adjacency(directions):
    out={}
    for f, ds in groups(directions).items():
        overlap=[]
        for i,a in enumerate(ds):
            for b in ds[i+1:]:
                if abs(float(wrap(a.longitude-b.longitude)))<=a.radius+b.radius+GUARD:
                    overlap.append([a.body,b.body])
        rows=[]
        for i,a in enumerate(ds):
            if len(ds)==1:
                rows.append({"body":a.body,"preceding":None,"following":None})
                continue
            p,n = ds[i-1],ds[(i+1)%len(ds)]
            rows.append({"body":a.body,
                         "preceding":{"body":p.body,"gap_deg":(a.longitude-p.longitude)%360,
                                      "gap_half_width_deg":a.radius+p.radius},
                         "following":{"body":n.body,"gap_deg":(n.longitude-a.longitude)%360,
                                      "gap_half_width_deg":a.radius+n.radius}})
        out[f]={"ordered_bodies":[x.body for x in ds],"neighbors":rows,
                "possibly_overlapping_bands":overlap,
                "center_order_only":bool(overlap)}
    return out


def derived_pairs(cfg):
    """Necessary relationships only. They never increase rank or certify an interval."""
    from .birth_workflow import Constraint
    result=[]
    for f, ds in groups(direction_from_constraints(cfg.constraints)).items():
        if len(ds)<2:continue
        pairs = [(ds[i],ds[(i+1)%len(ds)]) for i in range(len(ds))]
        by_name={d.body:d for d in ds}
        if "Sun" in by_name and "Moon" in by_name:
            pairs.append((by_name["Sun"],by_name["Moon"]))
        seen=set()
        for a,b in pairs:
            key=frozenset((a.body,b.body))
            if key in seen:continue
            seen.add(key)
            radius=a.radius+b.radius
            if radius>=180:continue
            # For the same frame, ayana cancels from the longitude difference.
            result.append(Constraint("GEO_"+str(len(result)+1),"relative_longitude",
                (b.body,a.body,f),(b.longitude-a.longitude)%360,
                radius,True,cfg.lb[a.body]+cfg.lb[b.body]))
    return result


def ray(d):
    planar=unit(d.longitude,0)
    row={"body":d.body,"longitude_deg":d.longitude,"longitude_half_width_deg":d.radius,
         "latitude_deg":d.latitude,"latitude_half_width_deg":d.latitude_radius,
         "latitude_basis":d.latitude_basis,"frame":d.frame,"observation_id":d.observation_id,
         "longitude_basis":d.longitude_basis,
         "longitude_plane_intersections_xyz":{k:(r*planar).tolist() for k,r in RADII.items()}}
    if d.latitude is None:
        row["direction_status"]="LONGITUDE_FAN"
        row["unit_direction_xyz"]=None
        row["shell_intersections_xyz"]=None
        if d.latitude_radius is not None:
            row["model_latitude_range_deg"]=[-d.latitude_radius,d.latitude_radius]
    else:
        row["direction_status"]="CENTER_RAY_WITH_UNCERTAINTY" if d.radius or d.latitude_radius else "MODEL_RAY"
        u=unit(d.longitude,d.latitude)
        row["unit_direction_xyz"]=u.tolist()
        row["shell_intersections_xyz"]={k:(r*u).tolist() for k,r in RADII.items()}
    return row


def possible_nakshatras(d, ayana):
    from .birth_workflow import NAKS
    center=d.longitude
    half=d.radius
    if d.frame=="tropical":
        if ayana is None:half+=AYANA_LIMIT
        else:center-=ayana
    # Include both adjoining sectors when an observation touches a boundary.
    size=360/27
    sectors=[]
    for i,n in enumerate(NAKS):
        if abs(float(wrap((i+.5)*size-center)))<=half+size/2+GUARD:
            sectors.append({"number":i+1,"name":n,"nirayana_start_deg":i*size,
                            "nirayana_end_deg":(i+1)*size})
    return {"nirayana_center_deg":center%360,"half_width_deg":min(180.,half),
            "possible_sectors":sectors,
            "basis":"AYANA_RANGE" if d.frame=="tropical" and ayana is None else "DECLARED_FRAME"}


def star_candidates(d, ayana, eps, nearest_count):
    """Conservative possible nearest catalogue stars under the ray uncertainties.

    The angular triangle inequality bounds the target uncertainty by the sum
    of longitude and latitude widths. On each ayana cell, polar-star motion
    is bounded by (sec(eps)+1) degrees per degree of ayana; a nirayana ray
    has an additional <=1 degree/degree motion in the tropical frame.
    Compare lower distances against the smallest available upper distance.
    This is a candidate set, not a new observation or physical star ID.
    """
    if d.latitude is None and d.latitude_radius is None:
        return {"status":"NEEDS_LATITUDE_BOUND","possible_nearest":[]}
    b=0. if d.latitude is None else d.latitude
    width=d.radius+(d.latitude_radius or 0.)
    cells=[(ayana,0.)] if ayana is not None else [(i+.5,.5) for i in range(-27,27)]
    stars=catalogue()
    candidates={}
    known=[]
    invalid=set()
    rate=1/math.cos(math.radians(eps))+1+(d.frame=="nirayana")
    for a,h in cells:
        target=unit((d.longitude+a) if d.frame=="nirayana" else d.longitude,b)
        bounds=[]
        for row in stars:
            name=row["name"]
            v,decl=polar_star(row,a,eps)
            if v is None:
                # The meridian construction may be invalid for some branches.
                # If an interval can still reach the valid declination range,
                # keep it as unresolved instead of discarding the reading.
                if abs(decl)-h<=90+GUARD:
                    bounds.append((name,0.,180.,False,None))
                invalid.add(name)
                continue
            dist=float(separation(target,v))
            error=width+rate*h+GUARD
            valid=abs(decl)+h<=90+GUARD
            if not valid:invalid.add(name)
            bounds.append((name,max(0.,dist-error),min(180.,dist+error),valid,dist))
            if ayana is not None:
                lon,lat=coordinates(v)
                known.append({"name":name,"angular_separation_deg":dist,
                    "tropical_longitude_deg":float(lon),"nirayana_longitude_deg":float((lon-a)%360),
                    "ecliptic_latitude_deg":float(lat),
                    "star_shell_xyz":(RADII["stars"]*unit(float((lon-a)%360) if d.frame=="nirayana" else float(lon),float(lat))).tolist(),
                    "shell_frame":d.frame,
                    "source_polar_longitude_deg":float(row["polar_longitude_deg"]),
                    "source_polar_latitude_deg":float(row["polar_latitude_deg"])})
        best=min((hi for _,_,hi,valid,_ in bounds if valid),default=180.)
        for name,lo,hi,_,dist in bounds:
            if lo<=best+GUARD:
                prev=candidates.get(name,[180.,0.])
                candidates[name]=[min(prev[0],lo),max(prev[1],hi)]
    ranked=sorted(known,key=lambda s:(s["angular_separation_deg"],s["name"]))
    return {"status":"CONDITIONAL_AYANA_ENVELOPE" if ayana is None else "DECLARED_AYANA_SOURCE_PROJECTION",
            "possible_nearest":[{"name":n,"angular_separation_enclosure_deg":bounds}
                                for n,bounds in sorted(candidates.items(),key=lambda item:(item[1][0],item[0]))],
            "nearest_center_rays":ranked[:nearest_count] if ayana is not None else [],
            "unresolved_polar_geometry":sorted(invalid),
            "catalogue_basis":"SS_VIII_POLAR_COORDINATES_RECONSTRUCTED_ON_DECLINATION_CIRCLE"}


def relation_report(directions):
    pairs=[]
    for f,ds in groups(directions).items():
        for i,a in enumerate(ds):
            for b in ds[i+1:]:
                row={"first":a.body,"second":b.body,"frame":f,
                    "second_minus_first_deg":(b.longitude-a.longitude)%360,
                    "half_width_deg":min(180.,a.radius+b.radius),
                    "shortest_longitude_separation_deg":abs(float(wrap(b.longitude-a.longitude)))}
                if a.latitude is not None and b.latitude is not None:
                    row["center_angular_separation_deg"]=float(separation(unit(a.longitude,a.latitude),unit(b.longitude,b.latitude)))
                else:row["center_angular_separation_deg"]=None
                pairs.append(row)
    return pairs


def sun_moon_relation(directions):
    out=[]
    for f,ds in groups(directions).items():
        d={x.body:x for x in ds}
        if not {"Sun","Moon"}<=set(d):continue
        sun,moon=d["Sun"],d["Moon"]
        elong=(moon.longitude-sun.longitude)%360
        radius=min(180.,sun.radius+moon.radius)
        out.append({"frame":f,"moon_minus_sun_deg":elong,"half_width_deg":radius,
            "possible_tithis":[i+1 for i in range(30) if abs(float(wrap((i+.5)*12-elong)))<=radius+6+GUARD],
            "possible_karanas":[i+1 for i in range(60) if abs(float(wrap((i+.5)*6-elong)))<=radius+3+GUARD],
            "qualification":"Derived from observed longitude bands; not independent evidence."})
    return out


def star_layer(eps, ayana, frames):
    rows=[{"name":s["name"],"polar_longitude_deg":float(s["polar_longitude_deg"]),
           "polar_latitude_deg":float(s["polar_latitude_deg"])} for s in catalogue()]
    directions={}
    if ayana is not None:
        for frame in frames:
            points=[]
            for row in catalogue():
                u,d=polar_star(row,ayana,eps)
                if u is None:
                    points.append({"name":row["name"],"status":"INVALID_DECLINATION_FOR_BRANCH","declination_deg":d})
                    continue
                l,b=coordinates(u);l=float((l-ayana)%360) if frame=="nirayana" else float(l)
                points.append({"name":row["name"],"longitude_deg":l,"latitude_deg":float(b),
                               "star_shell_xyz":(RADII["stars"]*unit(l,float(b))).tolist(),
                               "status":"SOURCE_PROJECTED"})
            directions[frame]=points
    return {"catalogue_size":len(rows),"source_polar_catalogue":rows,
            "resolved_directions_by_frame":directions,
            "status":"AYANA_UNRESOLVED_POLAR_CATALOGUE_ONLY" if ayana is None else "SOURCE_PROJECTED"}


def geometry_report(directions, eps, ayana, nearest_count, scope):
    from .birth_workflow import BODIES
    observations={d.body for d in directions}
    stars=[]
    for d in directions:
        if d.body in ("Sun","Moon"):
            stars.append({"body":d.body,"frame":d.frame,
                "nakshatras":possible_nakshatras(d,ayana),
                "source_star_candidates":star_candidates(d,ayana,eps,nearest_count)})
    return {"profile":PROFILE,"scope":scope,"shell_radii":RADII,
            "earth_center_xyz":[0.,0.,0.],"obliquity_deg":eps,"ayana_deg":ayana,
            "ayana_range_deg":[-AYANA_LIMIT,AYANA_LIMIT] if ayana is None else [ayana,ayana],
            "rays":[ray(d) for d in directions],"adjacency":adjacency(directions),
            "relative_directions":relation_report(directions),"sun_moon_elongation":sun_moon_relation(directions),
            "star_layer":star_layer(eps,ayana,groups(directions)),"sun_moon_star_layer":stars,
            "unobserved_grahas":[b for b in BODIES if b not in observations],
            "qualifications":["Normalized geocentric shells, not physical distances or heliocentric orbits.",
                "Longitude-plane intersections are not complete three-dimensional rays when latitude is unknown.",
                "Adjacency is a projected angular relationship, not an inferred position of an unobserved graha.",
                "Chapter VIII polar star reconstruction is a source-based spherical interpretation, not modern astrometry or authenticated observed identities.",
                "An inferred nakshatra sector or candidate star is not an independent birth constraint.",
                "Unknown epoch ayana is kept as a bounded range; no modern precession, empirical fit or calendar assumption is used."]}


def observed_geometry(cfg):
    report=geometry_report(direction_from_constraints(cfg.constraints),cfg.eps,None,
                           cfg.geometry["nearest_count"],"OBSERVED_BEFORE_DATE_SEARCH")
    report["obliquity_derivation"]=cfg.obliquity
    report["coordinate_system"]=cfg.coordinate_system
    if cfg.geometry["source_trace"]:
        report["source_kaksa"]=geometry_rules.kaksa()
    report["derived_necessary_relative_constraints"]=[
        {"id":c.id,"first":c.args[0],"second":c.args[1],"frame":c.args[2],
         "difference_deg":c.center,"tolerance_deg":c.radius}
        for c in cfg.geometry_pairs]
    report["non_longitude_constraint_ids"]=[c.id for c in cfg.constraints if c.kind not in ("longitude","rasi","nakshatra","ecliptic_latitude")]
    report["specified_reference_stars"]=[vars(s) for s in cfg.stars.values()]
    return report


def candidate_geometry(cfg,ev):
    from .birth_workflow import BODIES
    ds=[]
    for b in BODIES:
        lat=float(ev.latitude(b)[0])
        ds.append(Direction(b,float(ev.lon(b,cfg.default_frame)[0]),0.,cfg.default_frame,
                            lat,0.,"SS_MODEL_NODE_DIRECTION" if b in ("Rahu","Ketu") else "SOURCE_REPLAY_MODEL",b,"SOURCE_REPLAY_MODEL"))
    report=geometry_report(ds,cfg.eps,float(ev.aya()[0]),cfg.geometry["nearest_count"],
                           "SS_MODEL_CANDIDATE_REPRESENTATIVE")
    report["unobserved_grahas"]=[b for b in BODIES if b not in {d.body for d in direction_from_constraints(cfg.constraints)}]
    report["specified_reference_stars"]=[vars(s) for s in cfg.stars.values()]
    report["obliquity_derivation"]=cfg.obliquity
    report["coordinate_system"]=cfg.coordinate_system
    if cfg.geometry["source_trace"]:
        from fractions import Fraction
        t=Fraction.from_float(float(ev.t[0]))
        report["source_frame_trace"]=geometry_rules.frame_trace(t,cfg.sign)
        report["source_planet_projections"]=[geometry_rules.projection(t,b,cfg.witness,cfg.sign,cfg.eps)
                                             for b in geometry_rules.epoch_rules.BODIES]
    report["observer_horizon"]={"site_latitude_deg":cfg.lat,"site_longitude_deg":cfg.lon,
        "horizon_altitude_deg":{b:float(ev.altitude(ev.lon(b,"tropical"),ev.latitude(b))[0]) for b in ("Sun","Moon")},
        "basis":"GEOCENTRIC_LOCAL_ORIENTATION_NO_PARALLAX"}
    return report


def run_sky_geometry(req):
    """Pre-date angular geometry for exact longitude/latitude observations."""
    from .birth_workflow import obj, frame, body, num, integer, index, SIGN_NAMES, NAKS, Constraint
    obj(req,{"mode","profile","zodiac","witness","obliquity_deg","obliquity_mode","coordinate_origin","ayana_deg","constraints","geometry"},
        ("mode","constraints"),"sky geometry request")
    if req["mode"]!="sky_geometry" or req.get("profile",PROFILE)!=PROFILE:
        raise ValueError("invalid geometry profile")
    f=frame(req.get("zodiac","nirayana"))
    eps,obl=geometry_rules.resolve_obliquity(req,req.get("witness","GRETIL_NUMBER_WORDS"))
    origin=geometry_rules.coordinate_origin(req)
    aya=num(req["ayana_deg"],"declared ayana",-27,27) if "ayana_deg" in req else None
    opt=options(req.get("geometry",True))
    if opt is None:raise ValueError("standalone geometry cannot be disabled")
    raw=req["constraints"]
    if not isinstance(raw,list) or not 1<=len(raw)<=64:raise ValueError("1..64 angular observations required")
    cs=[];seen=set()
    for i,z in enumerate(raw):
        if not isinstance(z,dict):raise ValueError("constraint object required")
        k=z.get("kind");id=z.get("id","C%02d"%(i+1))
        if not isinstance(id,str) or not id.strip() or id in seen:raise ValueError("unique constraint IDs required")
        seen.add(id)
        if k=="longitude":
            obj(z,{"id","kind","body","longitude_deg","tolerance_deg","frame"},("body","longitude_deg","tolerance_deg"))
            b=body(z["body"]);a=(b,frame(z.get("frame",f)))
            center=num(z["longitude_deg"],"longitude",0,360)%360
            rad=num(z["tolerance_deg"],"tolerance",1e-7,180);circ=True
        elif k in ("rasi","nakshatra"):
            obj(z,{"id","kind","body","name","pada","frame"},("body","name"))
            b=body(z["body"]);ff=frame(z.get("frame","nirayana" if k=="nakshatra" else f))
            if k=="nakshatra" and ff!="nirayana":raise ValueError("nakshatra requires nirayana frame")
            i=index(z["name"],SIGN_NAMES if k=="rasi" else NAKS,"sign" if k=="rasi" else "nakshatra")
            size=30. if k=="rasi" else 360/27;lower=i*size
            if "pada" in z:
                if k!="nakshatra":raise ValueError("pada only for nakshatra")
                size/=4;lower+=(integer(z["pada"],"pada",1,4)-1)*size
            a=(b,ff);center=(lower+size/2)%360;rad=size/2;circ=True
        elif k=="ecliptic_latitude":
            obj(z,{"id","kind","body","latitude_deg","tolerance_deg"},("body","latitude_deg","tolerance_deg"))
            b=body(z["body"])
            if b in ("Rahu","Ketu"):raise ValueError("node latitude is not a physical observation")
            a=(b,);center=num(z["latitude_deg"],"latitude",-90,90)
            rad=num(z["tolerance_deg"],"tolerance",1e-7,180);circ=False
        else:raise ValueError("standalone geometry accepts longitude, rasi, nakshatra and ecliptic_latitude; other constraints use birth_workflow")
        cs.append(Constraint(id,k,a,center,rad,circ,0.))
    ds=direction_from_constraints(cs)
    if not ds:raise ValueError("at least one longitude or sector observation required")
    report=geometry_report(ds,eps,aya,opt["nearest_count"],"OBSERVED_NO_DATE_ASSUMED")
    report["obliquity_basis"]=obl["geometry_mode"]
    report["obliquity_derivation"]=obl
    report["coordinate_system"]=origin
    if opt["source_trace"]:report["source_kaksa"]=geometry_rules.kaksa()
    report["status"]="GEOMETRY_READY_DATE_UNDETERMINED"
    return report
