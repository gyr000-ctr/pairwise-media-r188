import math
import time

import pytest

import q25_dpswindow as pkg


def raises(fn, kind):
    table = {"TypeError": TypeError, "ValueError": ValueError, "IndexError": IndexError}
    try:
        fn()
    except Exception as exc:
        return isinstance(exc, table[kind])
    return False


def close(a, b, eps=1e-9):
    return abs(a - b) <= eps


CASES = [
    ("空历史为零", lambda: pkg.DpsWindow(2.0).dps(0.0) == 0.0 and pkg.DpsWindow(2.0).peak() == 0.0),
    ("单点逐位商", lambda: (lambda w: (w.add(0.0, 100.0), w.dps(0.0) == math.fsum([100.0]) / 3.0)[1])(pkg.DpsWindow(3.0))),
    ("同刻累加逐位商", lambda: (lambda w: (w.add(1.0, 10.0), w.add(1.0, 20.0), w.dps(1.0) == math.fsum([10.0, 20.0]) / 2.0)[2])(pkg.DpsWindow(2.0))),
    ("窗口求和逐位一致", lambda: (lambda w: (w.add(0.0, 4.0), w.add(1.0, 6.0), w.add(7.0, 50.0), w.dps(1.0) == math.fsum([4.0, 6.0]) / 3.0, w.dps(3.0) == math.fsum([6.0]) / 3.0)[3:])(pkg.DpsWindow(3.0)) == (True, True)),
    ("左开右闭端点", lambda: (lambda w: (w.add(0.0, 100.0), w.dps(2.0) == 0.0, w.dps(1.999999) == 100.0 / 2.0, w.dps(0.0) == 100.0 / 2.0)[1:])(pkg.DpsWindow(2.0)) == (True, True, True)),
    ("窗口完全滑出", lambda: (lambda w: (w.add(0.0, 100.0), w.add(3.0, 0.0), w.dps(3.0) == 0.0, w.dps(4.0) == 0.0)[2:])(pkg.DpsWindow(2.0)) == (True, True)),
    ("峰值对齐事件时刻", lambda: (lambda w: (w.add(0.0, 100.0), w.add(1.0, 50.0), w.add(4.0, 10.0), w.peak() == max(w.dps(t) for t in (0.0, 1.0, 4.0)))[3])(pkg.DpsWindow(2.0))),
    ("峰值不因滑出回落", lambda: (lambda w: (w.add(0.0, 100.0), w.add(5.0, 0.0), w.dps(5.0) == 0.0, w.peak() == 50.0)[3])(pkg.DpsWindow(2.0))),
    ("查询无副作用", lambda: (lambda w: (w.add(0.0, 60.0), w.dps(0.0), w.peak(), w.dps(0.0), w.dps(0.0) == 30.0, w.peak() == 30.0)[4:])(pkg.DpsWindow(2.0)) == (True, True)),
    ("重置后可接受更早时间", lambda: (lambda w: (w.add(5.0, 40.0), w.reset(), w.dps(5.0) == 0.0, w.peak() == 0.0, w.add(0.0, 10.0), close(w.dps(0.0), 5.0))[2:])(pkg.DpsWindow(2.0)) == (True, True, None, True)),
    ("时间回退抛 IndexError", lambda: (lambda w: (w.add(5.0, 1.0), raises(lambda: w.add(4.0, 1.0), "IndexError"), not raises(lambda: w.add(4.0, 1.0), "ValueError"))[1:])(pkg.DpsWindow(3.0)) == (True, True)),
    ("窗口取值非法", lambda: raises(lambda: pkg.DpsWindow(0.0), "ValueError") and raises(lambda: pkg.DpsWindow(-1.0), "ValueError") and raises(lambda: pkg.DpsWindow(float("nan")), "ValueError") and raises(lambda: pkg.DpsWindow(float("inf")), "ValueError")),
    ("窗口类型非法", lambda: raises(lambda: pkg.DpsWindow("2"), "TypeError") and raises(lambda: pkg.DpsWindow(True), "TypeError") and raises(lambda: pkg.DpsWindow(None), "TypeError")),
    ("伤害非法", lambda: raises(lambda: pkg.DpsWindow(2.0).add(0.0, -5.0), "ValueError") and raises(lambda: pkg.DpsWindow(2.0).add(0.0, float("nan")), "ValueError") and raises(lambda: pkg.DpsWindow(2.0).add(0.0, "1"), "TypeError")),
    ("时间非法", lambda: raises(lambda: pkg.DpsWindow(2.0).add(-1.0, 1.0), "ValueError") and raises(lambda: pkg.DpsWindow(2.0).dps(float("inf")), "ValueError") and raises(lambda: pkg.DpsWindow(2.0).dps(None), "TypeError") and not raises(lambda: pkg.DpsWindow(2.0).add(0.0, "1"), "ValueError")),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
