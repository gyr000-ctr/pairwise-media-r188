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
    ("clip01 端点与再映射", lambda: pkg.clip01(-3.0) == 0.0 and pkg.clip01(9.0) == 1.0 and pkg.clip01(0.5) == 0.5 and pkg.clip01(1e-30) == 1e-30 and pkg.reinhard(pkg.clip01(2.0)) == 0.5 and pkg.aces(pkg.clip01(3.0)) == pkg.aces(1.0)),
    ("LUT 规模与端点", lambda: (lambda lut: len(lut) == 9 and lut[0] == (0.0, 0.0) and lut[-1] == (pkg.reinhard(64.0), 64.0) and lut[4] == (pkg.reinhard(32.0), 32.0))(pkg.build_lut(8))),
    ("LUT 映射值严格递增", lambda: (lambda lut: all(lut[i][0] < lut[i + 1][0] for i in range(len(lut) - 1)) and all(lut[i][0] == pkg.reinhard(lut[i][1]) for i in range(len(lut))))(pkg.build_lut(1024))),
    ("二分反查精度", lambda: (lambda lut: max(abs(pkg.invert_reinhard(y, lut) - y / (1.0 - y)) for y in (0.01, 0.1, 0.25, 0.5, 0.75, 0.9)) <= 2e-3)(pkg.build_lut(1024))),
    ("反查端点精确", lambda: (lambda lut: pkg.invert_reinhard(0.0, lut) == 0.0 and pkg.invert_reinhard(lut[-1][0], lut) == 64.0 and pkg.invert_reinhard(pkg.reinhard(8.0), pkg.build_lut(1024)) == 8.0)(pkg.build_lut(8))),
    ("反查严格递增", lambda: (lambda lut: all(pkg.invert_reinhard(y, lut) < pkg.invert_reinhard(y + 0.05, lut) for y in (0.0, 0.1, 0.5, 0.8)) and pkg.invert_reinhard(0.9, lut) < pkg.invert_reinhard(0.95, lut))(pkg.build_lut(1024))),
    ("二分探测次数上界", lambda: (lambda lut: (pkg.invert_reinhard(0.5, lut), pkg.probes() >= 1 and pkg.probes() <= math.log2(len(lut)) + 1)[1])(pkg.build_lut(1024)) and (lambda lut: (pkg.invert_reinhard(0.01, lut), pkg.probes() <= math.log2(len(lut)) + 1)[1])(pkg.build_lut(16))),
    ("反查定义域与类型", lambda: raises(lambda: pkg.invert_reinhard(-0.1, pkg.build_lut(8)), "ValueError") and raises(lambda: pkg.invert_reinhard(1.0, pkg.build_lut(8)), "ValueError") and raises(lambda: pkg.invert_reinhard(float("nan"), pkg.build_lut(8)), "ValueError") and raises(lambda: pkg.invert_reinhard("0.5", pkg.build_lut(8)), "TypeError") and not raises(lambda: pkg.invert_reinhard(1.0, pkg.build_lut(8)), "TypeError")),
    ("正解负值与非有限", lambda: raises(lambda: pkg.reinhard(-0.5), "ValueError") and raises(lambda: pkg.aces(-1e-6), "ValueError") and raises(lambda: pkg.reinhard(float("nan")), "ValueError") and raises(lambda: pkg.aces(float("inf")), "ValueError") and raises(lambda: pkg.reinhard("0.5"), "TypeError") and raises(lambda: pkg.aces(True), "TypeError") and raises(lambda: pkg.build_lut(0), "ValueError") and raises(lambda: pkg.build_lut(2.0), "TypeError")),
    ("性能：三万次二分反查", lambda: (lambda t0: (lambda lut: len([pkg.invert_reinhard(i * 3.0e-5, lut) for i in range(30000)]) == 30000 and pkg.probes() <= 11 and time.perf_counter() - t0 < 0.4)(pkg.build_lut(1024)))(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
