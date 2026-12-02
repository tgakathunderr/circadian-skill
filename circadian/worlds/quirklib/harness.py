"""Builds task inputs and normalises outputs. Used both in the parent and inside the sandbox,
so it imports ``qk`` the same way in both places."""

try:
    import qk  # inside the sandbox
except ImportError:  # in the parent process
    from . import qk


def build(spec):
    kind, value = spec
    if kind == "raw":
        return value
    if kind == "Table":
        return qk.Table(value)
    if kind == "Store":
        return qk.Store(value)
    if kind == "Things":
        return [qk.Thing(**v) for v in value]
    if kind == "Counter":
        return qk.Counter(value)
    if kind == "Registry":
        return qk.Registry(value)
    if kind == "ThingRegistry":
        return qk.Registry({k: qk.Thing(**v) for k, v in value.items()})
    if kind == "Dates":
        return [qk.date(v) for v in value]
    if kind == "DateRegistry":
        return qk.Registry({k: qk.date(v) for k, v in value.items()})
    raise ValueError(f"unknown input kind {kind!r}")


def normalize(value):
    if value is qk.MISSING:
        return "qk.MISSING"
    if isinstance(value, qk.Counter):
        return value.most_common()
    if isinstance(value, qk.Date):
        return f"{value.year:04d}-{value.month + 1:02d}-{value.day:02d}"
    if isinstance(value, qk.Thing):
        return value.name
    if isinstance(value, qk.Table):
        return [normalize(r) for r in value.rows(1, len(value))]
    if isinstance(value, dict):
        return {str(k): normalize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [normalize(v) for v in value]
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return round(value, 6)
    try:  # numpy scalars and the like
        return round(float(value), 6)
    except (TypeError, ValueError):
        return repr(value)


def same(got, want, tol=1e-4):
    if isinstance(want, float) or isinstance(got, float):
        try:
            return abs(float(got) - float(want)) <= tol * max(1.0, abs(float(want)))
        except (TypeError, ValueError):
            return False
    if isinstance(want, list):
        return isinstance(got, list) and len(got) == len(want) and all(
            same(g, w, tol) for g, w in zip(got, want))
    if isinstance(want, dict):
        return isinstance(got, dict) and set(got) == set(want) and all(
            same(got[k], want[k], tol) for k in want)
    return got == want
