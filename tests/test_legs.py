from coolrig import legs, params

P = params.derive(params.defaults())


def test_legs_valid():
    ls = legs.legs(P)
    assert len(ls) == 4
    for s in ls:
        assert s.isValid() and len(s.Solids) == 1


def test_legs_on_floor():
    for s in legs.legs(P):
        bb = s.optimalBoundingBox()
        assert abs(bb.ZMin) < 0.01, bb
        assert any(f.Surface.TypeId == "Part::GeomPlane" and abs(f.BoundBox.ZMax) < 0.01 for f in s.Faces)


def test_leg_angles():
    for c in legs.CORNERS:
        a = legs.leg_axis_deg(P, c)
        assert a <= 30, (c, a)


def test_leg_params_change_shape():
    q = dict(P, leg_bow=0)
    r = dict(P, leg_bow=12)
    assert abs(legs.leg(q, "FL").Volume - legs.leg(r, "FL").Volume) > 1 or \
        legs.leg(q, "FL").BoundBox.YMax != legs.leg(r, "FL").BoundBox.YMax
