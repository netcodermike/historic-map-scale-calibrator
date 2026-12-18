from math import fsum, hypot, sqrt


def number(value, field, minimum, maximum):
    if type(value) not in (int, float) or not minimum <= value <= maximum:
        raise ValueError(f"{field} must be a finite number from {minimum} to {maximum}")
    return float(value)


def point(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("map endpoints must contain two coordinates in millimetres")
    return tuple(number(axis, "map coordinate", -1000000, 1000000) for axis in value)


def analyze(data):
    raw = data["baselines"]
    if not isinstance(raw, list) or not 2 <= len(raw) <= 1000:
        raise ValueError("enter 2 to 1000 mapped baselines")
    tolerance = number(data["tolerance_m"], "tolerance_m", 0, 100000000)
    baselines = []
    pairs = set()
    names = set()
    for baseline in raw:
        name = baseline["name"]
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 120 or name.strip() in names:
            raise ValueError("baseline names must be distinct nonempty labels")
        name = name.strip()
        names.add(name)
        a, b = point(baseline["from_mm"]), point(baseline["to_mm"])
        endpoints = tuple(sorted((a, b)))
        if endpoints in pairs:
            raise ValueError("enter distinct landmark pairs")
        pairs.add(endpoints)
        length = hypot(a[0] - b[0], a[1] - b[1])
        if length < 0.001:
            raise ValueError("mapped baselines must measure at least 0.001 mm")
        ground = number(baseline["ground_m"], "ground distance", 0.001, 100000000)
        baselines.append((name, length, ground))

    metres_per_mm = (fsum(length * ground for _, length, ground in baselines)
                     / fsum(length * length for _, length, _ in baselines))
    residuals = []
    readings = []
    for name, length, ground in baselines:
        predicted = metres_per_mm * length
        residual = ground - predicted
        residuals.append(residual)
        readings.append({
            "baseline": name,
            "map_length_mm": round(length, 3),
            "predicted_ground_m": round(predicted, 3),
            "residual_m": round(residual, 3),
            "outside_tolerance": abs(residual) > tolerance,
        })
    rms = sqrt(fsum(residual ** 2 for residual in residuals) / len(residuals))
    return {
        "largest_error_m": round(max(map(abs, residuals)), 3),
        "scale_denominator": round(metres_per_mm * 1000, 3),
        "ground_metres_per_map_mm": round(metres_per_mm, 6),
        "rms_residual_m": round(rms, 3),
        "baselines_outside_tolerance": sum(reading["outside_tolerance"] for reading in readings),
        "readings": readings,
    }

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8-sig")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
