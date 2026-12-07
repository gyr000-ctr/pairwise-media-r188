import math
import time

import pytest

import q25_stickcurve as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def close(a, b, eps=1e-9):
    return abs(a[0] - b[0]) <= eps and abs(a[1] - b[1]) <= eps


CASES = [
    ("死区内为零", lambda: pkg.apply(0.05, 0.0, 0.2, 1.0) == (0.0, 0.0) and pkg.apply(0.0, 0.0, 0.0, 1.0) == (0.0, 0.0)),
    ("幅值恰等于死区", lambda: pkg.apply(0.2, 0.0, 0.2, 1.0) == (0.0, 0.0) and pkg.apply(0.0, 0.35, 0.35, 2.0) == (0.0, 0.0)),
    ("线性曲线重映射", lambda: close(pkg.apply(0.6, 0.0, 0.2, 1.0), (0.5, 0.0)) and close(pkg.apply(1.0, 0.0, 0.2, 1.0), (1.0, 0.0))),
    ("幂曲线取值", lambda: close(pkg.apply(0.5, 0.0, 0.0, 2.0), (0.25, 0.0)) and close(pkg.apply(0.5, 0.0, 0.0, 0.5), (math.sqrt(0.5), 0.0))),
    ("超范围钳到单位圆", lambda: close(pkg.apply(3.0, 4.0, 0.1, 1.0), (0.6, 0.8))),
    ("方向保持不变", lambda: abs(pkg.apply(0.3, 0.4, 0.1, 2.0)[1] / pkg.apply(0.3, 0.4, 0.1, 2.0)[0] - 4.0 / 3.0) <= 1e-9),
    ("幅值单调不减", lambda: all(pkg.magnitude(*pkg.apply(m * 0.6, m * 0.8, 0.1, 2.0)) <= pkg.magnitude(*pkg.apply((m + 0.05) * 0.6, (m + 0.05) * 0.8, 0.1, 2.0)) for m in (0.1, 0.3, 0.6, 0.9))),
    ("反解往返一致", lambda: all(close(pkg.invert(*pkg.apply(x, y, 0.15, 1.7), 0.15, 1.7), (x, y)) for x, y in ((0.5, 0.0), (0.3, 0.4), (-0.6, 0.8)))),
    ("反解零点与端点", lambda: pkg.invert(0.0, 0.0, 0.2, 2.0) == (0.0, 0.0) and close(pkg.invert(1.0, 0.0, 0.2, 2.0), (1.0, 0.0))),
    ("反解方向保持", lambda: abs(pkg.invert(0.36, 0.48, 0.1, 2.0)[1] / pkg.invert(0.36, 0.48, 0.1, 2.0)[0] - 4.0 / 3.0) <= 1e-9),
    ("幅值计算", lambda: close((pkg.magnitude(3.0, 4.0), 0.0), (5.0, 0.0)) and pkg.magnitude(0.0, 0.0) == 0.0 and close((pkg.magnitude(-0.3, -0.4), 0.0), (0.5, 0.0))),
    ("死区非法", lambda: bad(lambda: pkg.apply(0.5, 0.0, 1.0, 1.0)) and bad(lambda: pkg.apply(0.5, 0.0, -0.1, 1.0)) and bad(lambda: pkg.apply(0.5, 0.0, float("nan"), 1.0))),
    ("曲线指数非正", lambda: bad(lambda: pkg.apply(0.5, 0.0, 0.0, 0.0)) and bad(lambda: pkg.apply(0.5, 0.0, 0.0, -2.0)) and bad(lambda: pkg.apply(0.5, 0.0, 0.0, float("inf")))),
    ("非有限输入", lambda: bad(lambda: pkg.apply(float("nan"), 0.0, 0.0, 1.0)) and bad(lambda: pkg.apply(float("inf"), 0.0, 0.0, 1.0)) and bad(lambda: pkg.magnitude(0.0, float("nan")))),
    ("反解非法参数", lambda: bad(lambda: pkg.invert(0.5, 0.0, 1.5, 1.0)) and bad(lambda: pkg.invert(float("nan"), 0.0, 0.1, 1.0)) and bad(lambda: pkg.invert(0.5, 0.0, 0.1, 0.0))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
