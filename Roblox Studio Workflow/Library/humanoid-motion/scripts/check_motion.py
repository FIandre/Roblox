"""Review evaluated XYZ tracks. Python 3.9+, standard library only."""
import argparse
import json
import math
import sys
from pathlib import Path


def require(test, message):
    if not test:
        raise ValueError(message)


def number(value):
    require(type(value) in (float, int) and math.isfinite(value), "expected finite number")
    return value


def xyz(v):
    require(isinstance(v, list) and len(v) == 3, "expected [x,y,z]")
    return tuple(number(x) for x in v)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def audit(doc):
    require(isinstance(doc, dict), "expected a JSON object")
    fps = number(doc["fps"])
    require(fps > 0, "fps must be positive")
    start = doc["start"]
    require(type(start) is int, "start must be an integer")
    tracks = doc["tracks"]
    require(isinstance(tracks, dict) and tracks, "no tracks")
    points = {k: [xyz(v) for v in vs] for k, vs in tracks.items()}
    n = len(next(iter(points.values())))
    require(n and all(len(v) == n for v in points.values()), "empty or unequal tracks")
    rules = doc["checks"]
    require(isinstance(rules, list) and rules, "no checks")
    counts = {"plant": 1, "gap": 2, "length": 2, "reach": 2, "height": 1,
              "bend": 3, "signed_bend": 5, "flight": 1, "speed": 1}
    results = []
    for i, rule in enumerate(rules, 1):
        require(isinstance(rule, dict), "expected a check object")
        kind = rule["type"]
        require(kind in counts, f"unknown check {kind}")
        names = rule["points"]
        require(isinstance(names, list) and len(names) == counts[kind], f"wrong points for {kind}")
        series = [points[k] for k in names]
        a, b = rule.get("frames", [start, start + n - 1])
        require(type(a) is int and type(b) is int and start <= a <= b < start+n,
                f"invalid interval for check {i}")
        allowed = {"type", "points", "frames", "label", "tol"}
        lo = hi = 0.0
        if kind in ("speed", "plant"):
            require(b > a, f"{kind} needs at least two frames")
        if kind == "plant" and "anchor" in rule:
            allowed.add("anchor")
            series.append(points[rule["anchor"]])
        if kind == "length":
            allowed.add("rest")
            lo = hi = number(rule["rest"])
            require(lo > 0, "rest length must be positive")
        if kind == "reach":
            allowed.add("lengths")
            l1, l2 = map(number, rule["lengths"])
            require(min(l1,l2) > 0, "segment lengths must be positive")
            lo, hi = abs(l1-l2), l1+l2
        if kind in ("bend", "signed_bend", "speed"):
            allowed.add("range")
            lo, hi = map(number, rule["range"])
            require(lo <= hi, "range must be ordered")
        if kind == "height":
            allowed.update(("axis", "floor"))
            axis = ["x", "y", "z"].index(rule["axis"])
            lo, hi = number(rule["floor"]), math.inf
        if kind == "flight":
            allowed.add("gravity")
            gravity = xyz(rule["gravity"])
            require(b-a >= 2, "flight needs at least three samples")
        require(not (set(rule) - allowed), f"unknown fields {set(rule) - allowed}")
        tol = number(rule["tol"])
        require(tol >= 0, "tol cannot be negative")
        values = []
        for f in range(a, b+1):
            j = f-start
            p = [s[j] for s in series]
            if kind == "plant":
                offset = sub(*p) if len(p) == 2 else p[0]
                if f == a:
                    initial = offset
                value = math.dist(offset, initial)
            elif kind in ("gap", "length", "reach"):
                value = math.dist(*p)
            elif kind == "height":
                value = p[0][axis]
            elif kind in ("bend", "signed_bend"):
                u, v = sub(p[1],p[0]), sub(p[2],p[1])
                if kind == "signed_bend":
                    # Project into the plane perpendicular to the reference axis.
                    axis_v = sub(p[4], p[3])
                    require(math.hypot(*axis_v) > 1e-10, f"zero bend axis at {f}")
                    normal = tuple(x/math.hypot(*axis_v) for x in axis_v)
                    u, v = cross(normal, u), cross(normal, v)
                require(min(math.hypot(*u), math.hypot(*v)) > 1e-10,
                        f"undefined bend at {f}")
                w = cross(u, v)
                sine = math.hypot(*w) if kind == "bend" else sum(x*y for x,y in zip(w,normal))
                value = math.degrees(math.atan2(sine, sum(x*y for x,y in zip(u,v))))
            elif kind == "speed":
                if f == a:
                    continue
                value = fps * math.dist(p[0], series[0][j-1])
            elif kind == "flight":
                # Constant-acceleration path through measured release and touch.
                t, duration = (f-a)/fps, (b-a)/fps
                first, last = series[0][a-start], series[0][b-start]
                predicted = [x + (y-x)*t/duration + g*t*(t-duration)/2
                             for x,y,g in zip(first,last,gravity)]
                value = math.dist(predicted, p[0])
            values.append((max(lo-value, value-hi, 0), f, number(value)))
        peak = max(values, key=lambda row: row[0] if row[0] else 0)
        bad = [f for err,f,_ in values if err > tol]
        results.append(dict(check=i, label=rule.get("label"," / ".join(names)), type=kind,
                            frames=[a,b], samples=len(values), min=min(x[2] for x in values),
                            max=max(x[2] for x in values), worst_frame=peak[1] if peak[0] else None,
                            max_deviation=peak[0], tol=tol, flagged=bad))
    return dict(fps=fps, frames=[start,start+n-1],
                status="review" if any(x["flagged"] for x in results) else "within limits",
                results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("take", type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.take.read_text(encoding="utf-8-sig")))
        print(json.dumps(result, indent=2, allow_nan=False))
        return int(result["status"] == "review")
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as error:
        print(f"Invalid take or missing field/track: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
