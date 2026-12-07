import math
import time

import pytest

import q25_dpswindow as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def close(a, b, eps=1e-9):
    return abs(a - b) <= eps


CASES = [
    ("空历史为零", lambda: pkg.DpsWindow(2.0).dps(0.0) == 0.0 and pkg.DpsWindow(2.0).peak() == 0.0),
    ("单点 DPS", lambda: ((lambda w: (w.add(0.0, 100.0), close(w.dps(0.0), 50.0))[1])(pkg.DpsWindow(2.0)))),
    ("同一时刻多点累加", lambda: ((lambda w: (w.add(1.0, 10.0), w.add(1.0, 20.0), close(w.dps(1.0), 15.0))[2])(pkg.DpsWindow(2.0)))),
    ("窗口完全滑出", lambda: ((lambda w: (w.add(0.0, 100.0), w.add(3.0, 0.0), w.dps(3.0) == 0.0)[2])(pkg.DpsWindow(2.0)))),
    ("左开右闭边界", lambda: ((lambda w: (w.add(0.0, 100.0), w.dps(2.0), close(w.dps(1.9), 50.0)))(pkg.DpsWindow(2.0)))[1:] == (0.0, True)),
    ("峰值取历史最大", lambda: ((lambda w: (w.add(0.0, 100.0), w.add(1.0, 50.0), close(w.peak(), 75.0))[2])(pkg.DpsWindow(2.0)))),
    ("峰值随事件上升", lambda: ((lambda w: (w.add(0.0, 100.0), w.add(1.0, 100.0), close(w.dps(0.0), 50.0), close(w.dps(1.0), 100.0), close(w.peak(), 100.0))[2:])(pkg.DpsWindow(2.0))) == (True, True, True)),
    ("重置后清空", lambda: ((lambda w: (w.add(0.0, 40.0), w.reset(), (w.dps(0.0), w.peak())))(pkg.DpsWindow(2.0)))[2] == (0.0, 0.0) and ((lambda w: (w.add(0.0, 40.0), w.reset(), w.add(0.0, 10.0), close(w.dps(0.0), 5.0))[3])(pkg.DpsWindow(2.0)))),
    ("时间回退报错", lambda: ((lambda w: (w.add(5.0, 1.0), bad(lambda: w.add(4.0, 1.0)), close(w.dps(4.0), 0.0))[1:])(pkg.DpsWindow(3.0))) == (True, True)),
    ("窗口非正报错", lambda: bad(lambda: pkg.DpsWindow(0.0)) and bad(lambda: pkg.DpsWindow(-1.0)) and bad(lambda: pkg.DpsWindow(float("nan")))),
    ("窗口内多点求和", lambda: ((lambda w: (w.add(0.0, 10.0), w.add(0.5, 20.0), w.add(0.75, 30.0), close(w.dps(0.75), 60.0))[3])(pkg.DpsWindow(1.0)))),
    ("窗口右端对齐", lambda: ((lambda w: (w.add(0.0, 10.0), w.add(1.0, 20.0), w.add(2.0, 30.0), (w.dps(1.0), w.dps(2.0)))[3])(pkg.DpsWindow(2.0))) == (15.0, 25.0)),
    ("非法伤害", lambda: ((lambda w: (w.add(0.0, 1.0), bad(lambda: w.add(0.0, -5.0)), bad(lambda: w.add(0.0, float("nan"))))[1:])(pkg.DpsWindow(2.0))) == (True, True)),
    ("非法时间", lambda: bad(lambda: pkg.DpsWindow(2.0).add(-1.0, 1.0)) and bad(lambda: pkg.DpsWindow(2.0).add(float("inf"), 1.0)) and bad(lambda: pkg.DpsWindow(2.0).dps(float("nan")))),
    ("查询无副作用", lambda: ((lambda w: (w.add(0.0, 60.0), w.dps(0.0), w.peak(), w.dps(0.0))[1:])(pkg.DpsWindow(2.0))) == (30.0, 30.0, 30.0)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
