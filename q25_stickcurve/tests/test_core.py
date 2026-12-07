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
    ("曲线一逐位等于线性重映射", lambda: pkg.apply(0.6, 0.0, 0.2, 1.0) == ((0.6 - 0.2) / (1.0 - 0.2), 0.0) and pkg.apply(0.7, 0.0, 0.25, 1.0) == ((0.7 - 0.25) / (1.0 - 0.25), 0.0) and pkg.apply(1.0, 0.0, 0.2, 1.0) == (1.0, 0.0)),
    ("幂曲线取值", lambda: close(pkg.apply(0.5, 0.0, 0.0, 2.0), (0.25, 0.0)) and close(pkg.apply(0.5, 0.0, 0.0, 0.5), (math.sqrt(0.5), 0.0)) and close(pkg.apply(0.5, 0.0, 0.2, 2.0), (((0.5 - 0.2) / 0.8) ** 2, 0.0))),
    ("超范围钳到单位圆", lambda: pkg.apply(3.0, 4.0, 0.1, 1.0) == (0.6, 0.8) and abs(pkg.magnitude(*pkg.apply(-30.0, 40.0, 0.0, 2.0)) - 1.0) <= 1e-12),
    ("方向保持不变", lambda: abs(pkg.apply(0.3, 0.4, 0.1, 2.0)[1] / pkg.apply(0.3, 0.4, 0.1, 2.0)[0] - 4.0 / 3.0) <= 1e-9 and abs(pkg.apply(-0.6, 0.8, 0.0, 3.0)[1] / pkg.apply(-0.6, 0.8, 0.0, 3.0)[0] + 4.0 / 3.0) <= 1e-9),
    ("同向幅值单调不减", lambda: all(pkg.magnitude(*pkg.apply(m * 0.6, m * 0.8, 0.1, 2.0)) <= pkg.magnitude(*pkg.apply((m + 0.05) * 0.6, (m + 0.05) * 0.8, 0.1, 2.0)) for m in (0.1, 0.3, 0.6, 0.9))),
    ("死区外反解往返", lambda: all(close(pkg.invert(*pkg.apply(x, y, 0.15, 1.7), 0.15, 1.7), (x, y)) for x, y in ((0.5, 0.0), (0.3, 0.4), (-0.6, 0.8)))),
    ("反解零点返回原点", lambda: pkg.invert(0.0, 0.0, 0.2, 2.0) == (0.0, 0.0) and pkg.invert(0.0, 0.0, 0.9, 0.5) == (0.0, 0.0)),
    ("反解端点不溢出", lambda: close(pkg.invert(1.0, 0.0, 0.25, 2.0), (1.0, 0.0)) and pkg.invert(1.0, 0.0, 0.25, 2.0) == (1.0, 0.0) and 0.25 <= pkg.magnitude(*pkg.invert(1.0, 0.0, 0.25, 0.5)) <= 1.0),
    ("反解幅值落在区间", lambda: all(0.2 <= pkg.magnitude(*pkg.invert(x, y, 0.2, 2.0)) <= 1.0 for x, y in ((1.0, 0.0), (0.0, 1.0), (2.0, 2.0), (0.05, 0.0)))),
    ("反解方向保持", lambda: abs(pkg.invert(0.36, 0.48, 0.1, 2.0)[1] / pkg.invert(0.36, 0.48, 0.1, 2.0)[0] - 4.0 / 3.0) <= 1e-9),
    ("幅值计算", lambda: pkg.magnitude(3.0, 4.0) == 5.0 and pkg.magnitude(0.0, 0.0) == 0.0 and close((pkg.magnitude(-0.3, -0.4), 0.0), (0.5, 0.0))),
    ("非数值抛 TypeError", lambda: raises(lambda: pkg.apply("0.5", 0.0, 0.1, 1.0), "TypeError") and raises(lambda: pkg.apply(0.5, None, 0.1, 1.0), "TypeError") and raises(lambda: pkg.apply(0.5, 0.0, True, 1.0), "TypeError") and not raises(lambda: pkg.apply("0.5", 0.0, 0.1, 1.0), "ValueError")),
    ("取值非法抛 ValueError", lambda: raises(lambda: pkg.apply(0.5, 0.0, 1.0, 1.0), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, -0.1, 1.0), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, 0.0, 0.0), "ValueError") and raises(lambda: pkg.apply(float("nan"), 0.0, 0.0, 1.0), "ValueError") and raises(lambda: pkg.invert(0.5, 0.0, 0.1, float("inf")), "ValueError")),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
