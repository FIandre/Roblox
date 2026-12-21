"""Map a lens ratio and impact timing to a new camera and frame clock.
python flight_timing.py --fps 30 --vfov 62 --zoom .5 --contact 59
python flight_timing.py --fps 138/5 --vfov 51 --zoom .68 --contact 112 --dark-ms 72
"""
from fractions import Fraction
from math import atan, tan, degrees, radians, isfinite
from argparse import ArgumentParser
import json

def plan(fps, vfov, zoom, contact, dark_ms=108):
    """Reference durations are in milliseconds. Angles share one fixed vertical gate."""
    fps=Fraction(str(fps))
    if fps<=0 or contact<0 or not 0<vfov<180 or not isfinite(zoom) or zoom<=0 or dark_ms<=0:
        raise ValueError('Use positive fps, zoom and duration, 0 < vfov < 180 and a nonnegative contact frame')
    # Convert cumulative boundaries to limit drift. Empty ranges disappear at low rates.
    def f(ms):
        return contact+int(fps*ms/1000+Fraction(1,2))
    marks=[0,36,36+dark_ms,72+dark_ms,144+dark_ms]
    names=['texture at contact','dark field, growing radial marks','pale reversal','restore local color']
    stages=[dict(phase=n,start=f(a),end=f(b)-1) for n,a,b in zip(names,marks,marks[1:]) if f(b)>f(a)]
    angle=degrees(2*atan(tan(radians(vfov/2))/zoom))
    return dict(fps=str(fps),base_vertical_degrees=vfov,relative_focal_length=zoom,vertical_degrees=round(angle,5),
                contact_seconds=round(float(contact/fps),6),stages_inclusive=stages,first_clear=f(marks[-1]),
                note='Proposed timing. Same vertical sensor gate. Does not measure a source camera.')
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('--fps',default='30')
    a.add_argument('--vfov',type=float,default=62)
    a.add_argument('--zoom',type=float,default=.5)
    a.add_argument('--contact',type=int,default=0)
    a.add_argument('--dark-ms',type=int,default=108)
    args=a.parse_args()
    try: print(json.dumps(plan(args.fps,args.vfov,args.zoom,args.contact,args.dark_ms),indent=2))
    except (ValueError,ZeroDivisionError) as err: a.error(str(err))
