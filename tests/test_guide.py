"""Guide (teaching mode): highlight the target, never click; detect the user's own click."""

from types import SimpleNamespace as NS

from horus.tools.guide import clicked_inside, target_rect


def test_rect_from_node_is_padded_and_from_point_is_a_box():
    r = target_rect(NS(bounding_box=NS(left=10, top=20, right=50, bottom=40)))
    assert (r.left, r.top, r.right, r.bottom) == (4, 14, 56, 46)
    r = target_rect(loc=[100, 100])
    assert (r.left, r.right) == (80, 120)


def test_user_click_inside_is_detected_outside_is_not():
    rect = target_rect(loc=[100, 100])
    t = [0.0]
    tick = lambda: t[0]
    step = lambda s: t.__setitem__(0, t[0] + s)
    clicks = iter([None, (500, 500), (101, 99)])
    assert clicked_inside(rect, 1.0, poll=lambda: next(clicks, None), clock=tick, sleep=step)
    t[0] = 0.0
    assert not clicked_inside(rect, 0.1, poll=lambda: (500, 500), clock=tick, sleep=step)
