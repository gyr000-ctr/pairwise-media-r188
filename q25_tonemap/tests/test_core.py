import math
import time

import pytest

import q25_tonemap as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def close(a, b, eps=1e-9):
    return abs(a - b) <= eps


CASES = [
    ("Reinhard 解析值", lambda: close(pkg.reinhard(0.0), 0.0) and close(pkg.reinhard(1.0), 0.5) and close(pkg.reinhard(3.0), 0.75) and close(pkg.reinhard(0.25), 0.2)),
    ("Reinhard 严格单调", lambda: all(pkg.reinhard(a) < pkg.reinhard(b) for a, b in ((0.0, 1e-6), (0.5, 0.6), (1.0, 2.0), (10.0, 11.0)))),
    ("Reinhard 趋于一", lambda: abs(pkg.reinhard(1e12) - 1.0) <= 1e-9 and pkg.reinhard(1e12) < 1.0),
    ("ACES 与解析式一致", lambda: close(pkg.aces(0.5), (0.5 * (2.51 * 0.5 + 0.03)) / (0.5 * (2.43 * 0.5 + 0.59) + 0.14)) and close(pkg.aces(0.0), 0.0) and close(pkg.aces(0.5), 0.6163, 1e-4)),
    ("ACES 严格单调", lambda: all(pkg.aces(i * 0.125) < pkg.aces((i + 1) * 0.125) for i in range(8))),
    ("ACES 上钳到一", lambda: pkg.aces(8.0) == 1.0 and pkg.aces(0.18) < 1.0 and pkg.aces(0.18) > 0.0),
    ("反解解析值", lambda: close(pkg.invert_reinhard(0.5), 1.0) and close(pkg.invert_reinhard(0.75), 3.0) and close(pkg.invert_reinhard(0.0), 0.0)),
    ("反解与正解互逆", lambda: all(abs(pkg.invert_reinhard(pkg.reinhard(x)) - x) <= 1e-9 for x in (0.0, 0.001, 0.18, 1.0, 4.0, 100.0))),
    ("反解严格单调", lambda: all(pkg.invert_reinhard(y) < pkg.invert_reinhard(y + 0.05) for y in (0.0, 0.1, 0.5, 0.8))),
    ("clip01 钳制", lambda: pkg.clip01(-3.0) == 0.0 and pkg.clip01(0.5) == 0.5 and pkg.clip01(9.0) == 1.0),
    ("clip01 端点与极小值", lambda: pkg.clip01(0.0) == 0.0 and pkg.clip01(1.0) == 1.0 and close(pkg.clip01(1e-30), 1e-30)),
    ("负值报错", lambda: bad(lambda: pkg.reinhard(-0.5)) and bad(lambda: pkg.aces(-1e-6)) and bad(lambda: pkg.invert_reinhard(-0.1))),
    ("NaN 报错", lambda: bad(lambda: pkg.reinhard(float("nan"))) and bad(lambda: pkg.invert_reinhard(float("nan"))) and bad(lambda: pkg.clip01(float("nan")))),
    ("非有限报错", lambda: bad(lambda: pkg.reinhard(float("inf"))) and bad(lambda: pkg.aces(float("inf"))) and bad(lambda: pkg.clip01(float("inf")))),
    ("反解定义域上界", lambda: bad(lambda: pkg.invert_reinhard(1.0)) and bad(lambda: pkg.invert_reinhard(1.5)) and bad(lambda: pkg.invert_reinhard(2.0))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
