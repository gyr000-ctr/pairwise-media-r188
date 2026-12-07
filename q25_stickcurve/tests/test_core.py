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


def zero(v):
    return v[0] == 0.0 and v[1] == 0.0


def nondecreasing(pairs, cfg):
    vals = [math.hypot(*pkg.apply(x, y, cfg)) for x, y in pairs]
    return all(vals[i] <= vals[i + 1] + 1e-15 for i in range(len(vals) - 1))


CASES = [
    ("死区内与边界归零", lambda: zero(pkg.apply(0.05, 0.0, {"deadzone": 0.2, "curve": 1.0})) and zero(pkg.apply(0.2, 0.0, {"deadzone": 0.2, "curve": 1.0})) and zero(pkg.apply(0.0, 0.0, {"deadzone": 0.0, "curve": 1.0})) and zero(pkg.apply(0.15, 0.18, {"deadzone": 0.2, "mode": "axis", "curve": 1.0})) and not zero(pkg.apply(0.15, 0.18, {"deadzone": 0.2, "curve": 1.0}))),
    ("两种死区互斥", lambda: close(pkg.apply(0.3, 0.4, {"deadzone": 0.2, "curve": 2.0, "mode": "axis"}), (0.6 * (64.0 / 255.0) ** 2.0, 0.8 * (64.0 / 255.0) ** 2.0), 1e-12) and close(pkg.apply(0.3, 0.4, {"deadzone": 0.2, "curve": 2.0}), (0.6 * (96.0 / 255.0) ** 2.0, 0.8 * (96.0 / 255.0) ** 2.0), 1e-12)),
    ("量化格点与缺省配置", lambda: pkg.apply(0.5, 0.0, {}) == (128.0 / 255.0, 0.0) and pkg.apply(0.5, 0.0, {"curve": 2.0}) == ((128.0 / 255.0) ** 2.0, 0.0) and close(pkg.apply(0.5, 0.0, {"deadzone": 0.2, "curve": 2.0}), ((96.0 / 255.0) ** 2.0, 0.0), 1e-12)),
    ("斜率表端点与严格递增", lambda: (lambda t: len(t) == 256 and t[0] == 0.0 and t[255] == 1.0 and t[128] == (128.0 / 255.0) ** 2.0 and all(t[i] < t[i + 1] for i in range(255)))(pkg.slope_table(2.0))),
    ("斜率表只按曲线建一次", lambda: (lambda n0: ([pkg.apply(0.5, 0.5, {"deadzone": 0.3, "curve": 1.7}) for _ in range(500)], pkg.precomputes() - n0)[1] == 1)(pkg.precomputes()) and (lambda n1: ([pkg.apply(0.5, 0.5, {"deadzone": 0.3, "curve": 1.7}) for _ in range(5)], pkg.precomputes() - n1)[1] == 0)(pkg.precomputes()) and (lambda n2: (pkg.slope_table(1.7), pkg.precomputes() - n2)[1] == 0)(pkg.precomputes()) and (lambda n3: (pkg.apply(0.5, 0.5, {"deadzone": 0.3, "curve": 2.5}), pkg.precomputes() - n3)[1] == 1)(pkg.precomputes())),
    ("每轴缩放", lambda: pkg.apply(0.3, 0.0, {"scale_x": 0.5, "deadzone": 0.0, "curve": 1.0}) == (38.0 / 255.0, 0.0) and pkg.apply(0.0, 0.4, {"scale_y": 0.5, "deadzone": 0.0, "curve": 1.0}) == (0.0, 51.0 / 255.0) and abs(pkg.apply(0.3, 0.4, {"scale_x": 2.0, "scale_y": 0.5, "deadzone": 0.0, "mode": "axis"})[1] / pkg.apply(0.3, 0.4, {"scale_x": 2.0, "scale_y": 0.5, "deadzone": 0.0, "mode": "axis"})[0] - 1.0 / 3.0) <= 1e-12),
    ("方向不变", lambda: (lambda a, b: abs(a[1] / a[0] - 4.0 / 3.0) <= 1e-12 and abs(b[1] / b[0] + 4.0 / 3.0) <= 1e-12 and pkg.apply(0.0, 0.9, {"deadzone": 0.1}) == (0.0, 227.0 / 255.0) and abs(pkg.apply(0.3, 0.1, {"deadzone": 0.0, "mode": "axis"})[1] / pkg.apply(0.3, 0.1, {"deadzone": 0.0, "mode": "axis"})[0] - 1.0 / 3.0) <= 1e-12)(pkg.apply(0.3, 0.4, {"deadzone": 0.1, "curve": 1.5}), pkg.apply(-0.6, 0.8, {"deadzone": 0.1, "curve": 1.5}))),
    ("幅值单调不减", lambda: nondecreasing([(0.6 * i * 0.01, 0.8 * i * 0.01) for i in range(150)], {"deadzone": 0.2, "curve": 1.5}) and nondecreasing([(0.6 * i * 0.01, 0.8 * i * 0.01) for i in range(150)], {"deadzone": 0.2, "curve": 1.5, "mode": "axis", "scale_x": 2.0, "scale_y": 0.5}) and nondecreasing([(0.6 * i * 0.01, 0.8 * i * 0.01) for i in range(150)], {"deadzone": 0.2, "curve": 1.5, "hysteresis": 0.1})),
    ("超范围钳到单位圆", lambda: pkg.apply(3.0, 4.0, {"deadzone": 0.1, "curve": 2.0}) == (0.6, 0.8) and pkg.apply(-30.0, 40.0, {"deadzone": 0.0, "curve": 3.0, "mode": "axis"}) == (-0.6, 0.8)),
    ("迟滞阈值序列", lambda: (lambda cfg, n0: (lambda outs: [o[0] == 0.0 and o[1] == 0.0 for o in outs] == [True, False, False, True, True, False, False] and pkg.toggles() - n0 == 3)([pkg.apply(0.6 * m, 0.8 * m, cfg) for m in (0.25, 0.35, 0.25, 0.2, 0.25, 0.35, 0.25)]))({"deadzone": 0.2, "hysteresis": 0.1, "curve": 1.0}, pkg.toggles())),
    ("死区边缘抖动零跃迁", lambda: (lambda cfg, n0: (lambda outs: all(o[0] == 0.0 for o in outs) and pkg.toggles() - n0 == 0)([pkg.apply(0.6 * m, 0.8 * m, cfg) for m in (0.21, 0.29, 0.22, 0.28, 0.21, 0.29, 0.21, 0.29)]))({"deadzone": 0.2, "hysteresis": 0.1, "curve": 1.0}, pkg.toggles())),
    ("无迟滞抖动翻转", lambda: (lambda cfg, n0: (lambda outs: [o[0] == 0.0 for o in outs] == [True, False, True, False, True] and pkg.toggles() - n0 >= 4)([pkg.apply(0.6 * m, 0.8 * m, cfg) for m in (0.19, 0.21, 0.19, 0.21, 0.19)]))({"deadzone": 0.2, "hysteresis": 0.0, "curve": 1.0}, pkg.toggles())),
    ("cfg 状态共享与隔离", lambda: (lambda a, b: not zero(pkg.apply(0.35, 0.0, a)) and zero(pkg.apply(0.25, 0.0, b)) and not zero(pkg.apply(0.25, 0.0, a)))({"deadzone": 0.2, "hysteresis": 0.1}, {"deadzone": 0.2, "hysteresis": 0.1})),
    ("类型与取值非法", lambda: raises(lambda: pkg.apply("0.5", 0.0, {}), "TypeError") and raises(lambda: pkg.apply(0.5, None, {}), "TypeError") and raises(lambda: pkg.apply(0.5, 0.0, None), "TypeError") and raises(lambda: pkg.apply(0.5, 0.0, {"deadzone": "0.1"}), "TypeError") and raises(lambda: pkg.apply(0.5, 0.0, {"deadzone": 1.0}), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, {"deadzone": -0.1}), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, {"curve": 0.0}), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, {"hysteresis": -0.1}), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, {"scale_y": 0.0}), "ValueError") and raises(lambda: pkg.apply(0.5, 0.0, {"mode": "diag"}), "ValueError") and raises(lambda: pkg.apply(float("inf"), 0.0, {}), "ValueError")),
    ("性能：五万次同参映射", lambda: (lambda t0: (lambda cfg: ([pkg.apply(0.6, 0.8, cfg) for _ in range(50000)], time.perf_counter() - t0 < 0.4)[1])({"deadzone": 0.25, "curve": 1.7, "hysteresis": 0.02}))(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
