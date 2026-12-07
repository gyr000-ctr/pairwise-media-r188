import math
import time

import pytest

import q25_stickcurve as pkg


def raises(fn, kind):
    table = {"TypeError": TypeError, "ValueError": ValueError, "IndexError": IndexError}
    try:
        fn()
    except Exception as exc:
        return isinstance(exc, table[kind])
    return False


def close(a, b, eps=1e-9):
    return abs(a[0] - b[0]) <= eps and abs(a[1] - b[1]) <= eps


CASES = [
    ("死区内输出原点", lambda: pkg.apply(0.05, 0.0, 0.2, 1.0) == (0.0, 0.0) and pkg.apply(0.0, 0.0, 0.0, 1.0) == (0.0, 0.0) and pkg.apply(0.1, 0.1, 0.5, 3.0) == (0.0, 0.0)),
    ("幅值恰等于死区", lambda: pkg.apply(0.2, 0.0, 0.2, 1.0) == (0.0, 0.0) and pkg.apply(0.0, 0.35, 0.35, 2.0) == (0.0, 0.0) and pkg.apply(0.25, 0.0, 0.25, 0.5) == (0.0, 0.0)),
    ("曲线一逐位等于格点", lambda: pkg.apply(0.6, 0.0, 0.2, 1.0) == (128.0 / 255.0, 0.0) and pkg.apply(1.0, 0.0, 0.2, 1.0) == (1.0, 0.0) and pkg.apply(0.75, 0.0, 0.0, 1.0) == (191.0 / 255.0, 0.0)),
    ("斜率表规模与端点", lambda: (lambda t: len(t) == 256 and t[0] == 0.0 and t[255] == 1.0 and t[128] == (128.0 / 255.0) ** 2.0)(pkg.slope_table(0.2, 2.0))),
    ("斜率表严格递增", lambda: (lambda t: all(t[i] < t[i + 1] for i in range(255)) and all(t[i] == (i / 255.0) ** 1.7 for i in range(0, 256, 17)))(pkg.slope_table(0.1, 1.7))),
    ("幂曲线量化取值", lambda: pkg.apply(0.5, 0.0, 0.0, 2.0) == ((128.0 / 255.0) ** 2.0, 0.0) and close(pkg.apply(0.5, 0.0, 0.0, 0.5), ((128.0 / 255.0) ** 0.5, 0.0)) and close(pkg.apply(0.5, 0.0, 0.2, 2.0), ((96.0 / 255.0) ** 2.0, 0.0))),
    ("超范围钳到单位圆", lambda: pkg.apply(3.0, 4.0, 0.1, 1.0) == (0.6, 0.8) and abs(pkg.magnitude(*pkg.apply(-30.0, 40.0, 0.0, 2.0)) - 1.0) <= 1e-12),
    ("方向保持不变", lambda: abs(pkg.apply(0.3, 0.4, 0.1, 2.0)[1] / pkg.apply(0.3, 0.4, 0.1, 2.0)[0] - 4.0 / 3.0) <= 1e-9 and abs(pkg.apply(-0.6, 0.8, 0.0, 3.0)[1] / pkg.apply(-0.6, 0.8, 0.0, 3.0)[0] + 4.0 / 3.0) <= 1e-9),
    ("同向幅值单调不减", lambda: all(pkg.magnitude(*pkg.apply(m * 0.6, m * 0.8, 0.1, 2.0)) <= pkg.magnitude(*pkg.apply((m + 0.05) * 0.6, (m + 0.05) * 0.8, 0.1, 2.0)) for m in (0.1, 0.3, 0.6, 0.9))),
    ("死区外反解往返", lambda: all(close(pkg.invert(*pkg.apply(x, y, 0.15, 1.7), 0.15, 1.7), (x, y), 5e-3) for x, y in ((0.5, 0.0), (0.3, 0.4), (-0.6, 0.8))) and all(close(pkg.invert(*pkg.apply(x, 0.0, 0.0, 2.5), 0.0, 2.5), (x, 0.0), 5e-3) for x in (0.2, 0.55, 0.95))),
    ("反解零点与端点不溢出", lambda: pkg.invert(0.0, 0.0, 0.2, 2.0) == (0.0, 0.0) and pkg.invert(1.0, 0.0, 0.25, 2.0) == (1.0, 0.0) and 0.25 <= pkg.magnitude(*pkg.invert(1.0, 0.0, 0.25, 0.5)) <= 1.0 and all(0.2 <= pkg.magnitude(*pkg.invert(x, y, 0.2, 2.0)) <= 1.0 for x, y in ((1.0, 0.0), (0.0, 1.0), (2.0, 2.0), (0.05, 0.0)))),
    ("同参只预计算一次", lambda: (lambda n0: ([pkg.apply(0.5, 0.5, 0.3, 1.7) for _ in range(500)], pkg.precomputes() - n0)[1] == 1)(pkg.precomputes()) and (lambda n1: ([pkg.apply(0.5, 0.5, 0.3, 2.5) for _ in range(5)], pkg.precomputes() - n1)[1] == 1)(pkg.precomputes()) and (lambda n2: ([pkg.apply(0.5, 0.5, 0.3, 1.7) for _ in range(5)], pkg.precomputes() - n2)[1] == 0)(pkg.precomputes()) and (lambda n3: (pkg.invert(0.5, 0.0, 0.3, 1.7), pkg.precomputes() - n3)[1] == 0)(pkg.precomputes())),
    ("非数值抛 TypeError", lambda: raises(lambda: pkg.apply("0.5", 0.0, 0.1, 1.0), "TypeError") and raises(lambda: pkg.apply(0.5, None, 0.1, 1.0), "TypeError") and raises(lambda: pkg.apply(0.5, 0.0, True, 1.0), "TypeError") and raises(lambda: pkg.slope_table("0.1", 1.0), "TypeError") and not raises(lambda: pkg.apply("0.5", 0.0, 0.1, 1.0), "ValueError")),
    ("取值非法抛 ValueError", lambda: raises(lambda: pkg.apply(0.5, 0.0, 1.0, 1.0), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, -0.1, 1.0), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, 0.0, 0.0), "ValueError") and raises(lambda: pkg.apply(float("nan"), 0.0, 0.0, 1.0), "ValueError") and raises(lambda: pkg.invert(0.5, 0.0, 0.1, float("inf")), "ValueError") and raises(lambda: pkg.slope_table(0.2, -1.0), "ValueError")),
    ("性能：五万次同参映射", lambda: (lambda t0: len([pkg.apply(0.6, 0.8, 0.25, 1.7) for _ in range(50000)]) == 50000 and time.perf_counter() - t0 < 0.4)(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
