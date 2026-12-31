"""Joint registry: what each bolt clamps and how deep its hole is."""

_JOINTS = []


def joint(name, clamp, depth=None):
    """clamp: head seat to nut. depth: head seat to the end of the hole."""
    _JOINTS.append({"name": name, "clamp": clamp, "depth": depth})


def joints():
    return list(_JOINTS)


def reset():
    _JOINTS.clear()
