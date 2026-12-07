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


def raw(x):
    return (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)


W1 = (1.0 * (2.51 * 1.0 + 0.03)) / (1.0 * (2.43 * 1.0 + 0.59) + 0.14)


def iters_for(pairs):
    out = []
    for y, w in pairs:
        pkg.invert_aces(y, w)
        out.append(pkg.iterations())
    return out


CASES = [
    ("曲线族端点精确", lambda: all(pkg.aces(0.0, w) == 0.0 and pkg.aces(1.0, w) == w for w in (0.05, 0.3, 0.62, 0.78, 1.0))),
    ("白点缩放逐位解析", lambda: (lambda: pkg.aces(0.5) == raw(0.5) / W1 and pkg.aces(0.5, 0.5) == raw(0.5) / W1 * 0.5 and pkg.aces(2.0, 0.25) == raw(2.0) / W1 * 0.25)()),
    ("严格单调且不钳位", lambda: all(pkg.aces(a, w) < pkg.aces(b, w) for w in (0.4, 0.78, 1.0) for a, b in ((0.0, 1e-9), (0.5, 0.500001), (1.0, 1.000001), (8.0, 8.5), (63.0, 64.0))) and pkg.aces(64.0) > 1.0),
    ("反解端点精确", lambda: pkg.invert_aces(0.0, 0.3) == 0.0 and pkg.invert_aces(1.0, 1.0) == 1.0 and pkg.invert_aces(0.62, 0.62) == 1.0 and pkg.invert_aces(1.0, 0.78) > 10.0),
    ("输出残差上界", lambda: all(abs(pkg.aces(pkg.invert_aces(q * pkg.aces(1e9, w), w), w) - q * pkg.aces(1e9, w)) <= 1e-12 for w in (0.3, 0.78, 1.0) for q in (0.05, 0.2, 0.5, 0.8, 0.95))),
    ("反解严格递增", lambda: all(pkg.invert_aces(a, 0.78) < pkg.invert_aces(b, 0.78) for a, b in ((0.0, 0.01), (0.1, 0.2), (0.3, 0.4), (0.6, 0.7), (0.9, 0.95), (0.99, 0.999)))),
    ("往返还原输入", lambda: all(abs(pkg.invert_aces(pkg.aces(x, w), w) - x) <= 1e-8 for w in (0.3, 0.78, 1.0) for x in (0.01, 0.3, 1.0, 2.0, 3.0))),
    ("白点线性缩放", lambda: pkg.aces(0.7, 0.25) == pkg.aces(0.7, 1.0) * 0.25 and pkg.aces(0.7, 0.5) == pkg.aces(0.7, 1.0) * 0.5 and pkg.aces(0.7, 0.125) == pkg.aces(0.7, 1.0) * 0.125),
    ("y 趋近 1 的硬解", lambda: (lambda x: 1 <= pkg.iterations() <= 64 and x > 10.0 and abs(pkg.aces(x, 0.78) - 1.0) <= 1e-12)(pkg.invert_aces(1.0, 0.78))),
    ("迭代计数有界且可复现", lambda: all(1 <= k <= 64 for k in iters_for([(0.001, 0.9), (0.05, 0.9), (0.3, 0.9), (0.7, 0.9), (0.95, 0.9)])) and (lambda k: (pkg.invert_aces(0.5, 0.9), pkg.iterations() == k)[1])((pkg.invert_aces(0.5, 0.9), pkg.iterations())[1])),
    ("可解范围上界", lambda: raises(lambda: pkg.invert_aces(1.29, 1.0), "ValueError") and raises(lambda: pkg.invert_aces(0.7, 0.5), "ValueError") and raises(lambda: pkg.invert_aces(1.01, 0.78), "ValueError") and not raises(lambda: pkg.invert_aces(0.6, 0.5), "ValueError")),
    ("非数值抛 TypeError", lambda: raises(lambda: pkg.aces("0.5"), "TypeError") and raises(lambda: pkg.aces(True), "TypeError") and raises(lambda: pkg.invert_aces(None), "TypeError") and raises(lambda: pkg.aces(0.5, "1"), "TypeError") and raises(lambda: pkg.invert_aces(0.5, True), "TypeError")),
    ("负值与非有限抛 ValueError", lambda: raises(lambda: pkg.aces(-0.1), "ValueError") and raises(lambda: pkg.aces(float("inf")), "ValueError") and raises(lambda: pkg.aces(float("nan")), "ValueError") and raises(lambda: pkg.invert_aces(-0.1), "ValueError") and raises(lambda: pkg.invert_aces(float("nan")), "ValueError")),
    ("白点取值边界", lambda: raises(lambda: pkg.aces(0.5, 0.0), "ValueError") and raises(lambda: pkg.aces(0.5, -0.1), "ValueError") and raises(lambda: pkg.aces(0.5, 1.5), "ValueError") and pkg.aces(2.0, 1.0) > 0.0 and not raises(lambda: pkg.aces(0.5, 1.0), "ValueError")),
    ("性能：两万次牛顿反解", lambda: (lambda t0: len([pkg.invert_aces(0.05 + 0.00003 * i, 0.8) for i in range(20000)]) == 20000 and pkg.iterations() <= 64 and time.perf_counter() - t0 < 0.4)(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
