import math
import time

import pytest

import q25_tonemap as pkg


def raises(fn, kind):
    table = {"TypeError": TypeError, "ValueError": ValueError, "IndexError": IndexError}
    try:
        fn()
    except Exception as exc:
        return isinstance(exc, table[kind])
    return False


def close(a, b, eps=1e-9):
    return abs(a - b) <= eps


EDGE = 1.0 - 2.0 ** -52


CASES = [
    ("Reinhard 逐位解析值", lambda: pkg.reinhard(0.5) == 0.5 / (1.0 + 0.5) and pkg.reinhard(3.0) == 3.0 / (1.0 + 3.0) and pkg.reinhard(0.0) == 0.0),
    ("Reinhard 互反求和为一", lambda: all(abs(pkg.reinhard(x) + pkg.reinhard(1.0 / x) - 1.0) <= 1e-15 for x in (0.25, 0.5, 2.0, 4.0, 8.0))),
    ("Reinhard 严格递增且趋一", lambda: all(pkg.reinhard(a) < pkg.reinhard(b) for a, b in ((0.0, 1e-6), (0.5, 0.6), (1.0, 2.0), (10.0, 11.0))) and pkg.reinhard(1e12) < 1.0 and 1.0 - pkg.reinhard(1e12) <= 1e-9),
    ("ACES 逐位解析式", lambda: pkg.aces(0.5) == (0.5 * (2.51 * 0.5 + 0.03)) / (0.5 * (2.43 * 0.5 + 0.59) + 0.14) and pkg.aces(1.0) == (1.0 * (2.51 * 1.0 + 0.03)) / (1.0 * (2.43 * 1.0 + 0.59) + 0.14) and pkg.aces(0.0) == 0.0),
    ("ACES 严格递增后钳位", lambda: all(pkg.aces(i * 0.125) < pkg.aces((i + 1) * 0.125) for i in range(8)) and pkg.aces(8.0) == 1.0 and pkg.aces(64.0) == 1.0),
    ("反解端点逐位闭合", lambda: pkg.reinhard(pkg.invert_reinhard(EDGE)) == EDGE and pkg.invert_reinhard(EDGE) == EDGE / (1.0 - EDGE) and pkg.invert_reinhard(0.0) == 0.0),
    ("反解逐位解析值", lambda: pkg.invert_reinhard(0.5) == 0.5 / (1.0 - 0.5) and pkg.invert_reinhard(0.75) == 0.75 / (1.0 - 0.75) and pkg.invert_reinhard(0.2) == 0.2 / (1.0 - 0.2)),
    ("反解与正解互逆", lambda: all(abs(pkg.invert_reinhard(pkg.reinhard(x)) - x) <= 1e-9 for x in (0.001, 0.18, 1.0, 4.0, 100.0))),
    ("反解严格递增", lambda: all(pkg.invert_reinhard(y) < pkg.invert_reinhard(y + 0.05) for y in (0.0, 0.1, 0.5, 0.8)) and pkg.invert_reinhard(0.9) < pkg.invert_reinhard(0.99)),
    ("clip01 端点与钳制", lambda: pkg.clip01(-3.0) == 0.0 and pkg.clip01(9.0) == 1.0 and pkg.clip01(0.5) == 0.5 and pkg.clip01(1e-30) == 1e-30 and pkg.clip01(0.0) == 0.0 and pkg.clip01(1.0) == 1.0),
    ("clip01 后再映射", lambda: pkg.reinhard(pkg.clip01(2.0)) == 0.5 and pkg.reinhard(pkg.clip01(-1.0)) == 0.0 and pkg.aces(pkg.clip01(3.0)) == pkg.aces(1.0)),
    ("负值抛 ValueError", lambda: raises(lambda: pkg.reinhard(-0.5), "ValueError") and raises(lambda: pkg.aces(-1e-6), "ValueError") and raises(lambda: pkg.invert_reinhard(-0.1), "ValueError")),
    ("非数值抛 TypeError", lambda: raises(lambda: pkg.reinhard("0.5"), "TypeError") and raises(lambda: pkg.aces(True), "TypeError") and raises(lambda: pkg.clip01(None), "TypeError") and not raises(lambda: pkg.reinhard("0.5"), "ValueError")),
    ("非有限抛 ValueError", lambda: raises(lambda: pkg.reinhard(float("nan")), "ValueError") and raises(lambda: pkg.aces(float("inf")), "ValueError") and raises(lambda: pkg.clip01(float("nan")), "ValueError")),
    ("反解定义域上界", lambda: raises(lambda: pkg.invert_reinhard(1.0), "ValueError") and raises(lambda: pkg.invert_reinhard(1.5), "ValueError") and raises(lambda: pkg.invert_reinhard(float("nan")), "ValueError")),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
