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


def code(v):
    q = int(raw(v) / W1 * 255.0 + 0.5)
    return 0 if q < 0 else (255 if q > 255 else q)


def iters_for(pairs):
    out = []
    for y, w in pairs:
        pkg.invert_aces(y, w)
        out.append(pkg.iterations())
    return out


def mono(w):
    prev = None
    for k in range(256):
        v = pkg.decode_rgb((k, k, k), w)[0]
        if prev is not None and not v > prev:
            return False
        prev = v
    return True


CASES = [
    ("曲线族端点精确", lambda: all(pkg.aces(0.0, w) == 0.0 and pkg.aces(1.0, w) == w for w in (0.05, 0.3, 0.62, 0.78, 1.0))),
    ("白点缩放逐位解析", lambda: (lambda: pkg.aces(0.5) == raw(0.5) / W1 and pkg.aces(0.5, 0.5) == raw(0.5) / W1 * 0.5 and pkg.aces(2.0, 0.25) == raw(2.0) / W1 * 0.25)()),
    ("严格单调且不钳位", lambda: all(pkg.aces(a, w) < pkg.aces(b, w) for w in (0.4, 0.78, 1.0) for a, b in ((0.0, 1e-9), (0.5, 0.500001), (1.0, 1.000001), (8.0, 8.5), (63.0, 64.0))) and pkg.aces(64.0) > 1.0),
    ("反解端点与残差上界", lambda: pkg.invert_aces(0.0, 0.3) == 0.0 and pkg.invert_aces(1.0, 1.0) == 1.0 and pkg.invert_aces(0.62, 0.62) == 1.0 and pkg.invert_aces(1.0, 0.78) > 10.0 and all(abs(pkg.aces(pkg.invert_aces(q * pkg.aces(1e9, w), w), w) - q * pkg.aces(1e9, w)) <= 1e-12 for w in (0.3, 0.78, 1.0) for q in (0.05, 0.2, 0.5, 0.8, 0.95))),
    ("反解严格递增", lambda: all(pkg.invert_aces(a, 0.78) < pkg.invert_aces(b, 0.78) for a, b in ((0.0, 0.01), (0.1, 0.2), (0.3, 0.4), (0.6, 0.7), (0.9, 0.95), (0.99, 0.999)))),
    ("八位闭环误差不超 2/255", lambda: all(abs(pkg.decode_rgb(pkg.encode_rgb((v, v, v), w), w)[i] - v) <= 2.0 / 255.0 for w in (0.3, 0.78, 1.0) for v in (0.0, 0.001, 0.02, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 1.0) for i in (0, 1, 2))),
    ("量化无死区", lambda: all(mono(w) for w in (0.3, 0.78, 1.0))),
    ("每个码值可达", lambda: all(pkg.encode_rgb((x, x, x), w) == (k, k, k) for w in (0.3, 0.9) for k in range(256) for x in [pkg.decode_rgb((k, k, k), w)[0]])),
    ("三通道独立量化", lambda: pkg.encode_rgb((0.3, 0.6, 0.9)) == (code(0.3), code(0.6), code(0.9)) and pkg.encode_rgb((0.0, 0.5, 1.0)) == (0, code(0.5), 255) and pkg.encode_rgb((0.7, 0.7, 0.2)) == (code(0.7), code(0.7), code(0.2)) and len(pkg.decode_rgb((0, 128, 255))) == 3 and pkg.decode_rgb((0, 128, 255))[0] == 0.0 and pkg.decode_rgb((0, 128, 255))[2] == 1.0 and pkg.decode_rgb((0, 128, 255))[1] > 0.1),
    ("链路迭代累计等于逐通道之和", lambda: (lambda cs: (lambda ss: len(ss) == 3 and sum(ss) == (pkg.decode_rgb(cs, 0.8), pkg.iterations())[1] and 3 <= sum(ss) <= 64 and all(1 <= k <= 64 for k in ss))([(pkg.invert_aces(q / 255.0 * 0.8, 0.8), pkg.iterations())[1] for q in cs]))((0, 128, 255))),
    ("迭代计数有界并每次更新", lambda: all(1 <= k <= 64 for k in iters_for([(0.001, 0.9), (0.05, 0.9), (0.3, 0.9), (0.7, 0.9), (0.95, 0.9)])) and (lambda cs: (lambda k: len(cs) == 3 and pkg.decode_rgb(cs, 0.9) is not None and pkg.iterations() == k and (pkg.invert_aces(0.37, 0.9), 1 <= pkg.iterations() <= 64 and pkg.iterations() <= k)[1])((pkg.decode_rgb(cs, 0.9), pkg.iterations())[1]))((10, 120, 240))),
    ("黑白端点精确闭环", lambda: pkg.encode_rgb((0.0, 0.0, 0.0)) == (0, 0, 0) and pkg.encode_rgb((1.0, 1.0, 1.0)) == (255, 255, 255) and pkg.decode_rgb((0, 0, 0)) == (0.0, 0.0, 0.0) and pkg.decode_rgb((255, 255, 255)) == (1.0, 1.0, 1.0) and pkg.decode_rgb((255, 255, 255), 0.5) == (1.0, 1.0, 1.0) and pkg.encode_rgb((1.0, 1.0, 1.0), 0.5) == (255, 255, 255)),
    ("分量与码值非法", lambda: raises(lambda: pkg.encode_rgb("abc"), "TypeError") and raises(lambda: pkg.encode_rgb((0.1, 0.2)), "ValueError") and raises(lambda: pkg.encode_rgb((0.1, 0.2, "0.3")), "TypeError") and raises(lambda: pkg.encode_rgb((0.1, 0.2, 1.5)), "ValueError") and raises(lambda: pkg.encode_rgb((0.1, 0.2, float("nan"))), "ValueError") and raises(lambda: pkg.encode_rgb((0.1, 0.2, True)), "TypeError") and raises(lambda: pkg.decode_rgb((1, 2)), "ValueError") and raises(lambda: pkg.decode_rgb((1, 2, 256)), "ValueError") and raises(lambda: pkg.decode_rgb((1, 2, 3.0)), "TypeError") and raises(lambda: pkg.decode_rgb((1, 2, True)), "TypeError") and raises(lambda: pkg.decode_rgb("xyz"), "TypeError")),
    ("白点与可解范围", lambda: raises(lambda: pkg.invert_aces(1.29, 1.0), "ValueError") and raises(lambda: pkg.invert_aces(0.7, 0.5), "ValueError") and raises(lambda: pkg.invert_aces(1.01, 0.78), "ValueError") and raises(lambda: pkg.aces(0.5, 0.0), "ValueError") and raises(lambda: pkg.aces(0.5, 1.5), "ValueError") and raises(lambda: pkg.encode_rgb((0.5, 0.5, 0.5), 0.0), "ValueError") and raises(lambda: pkg.decode_rgb((1, 2, 3), 2.0), "ValueError") and raises(lambda: pkg.aces("0.5"), "TypeError") and raises(lambda: pkg.invert_aces(None), "TypeError") and not raises(lambda: pkg.invert_aces(0.6, 0.5), "ValueError")),
    ("性能：两万次牛顿反解", lambda: (lambda t0: len([pkg.invert_aces(0.05 + 0.00003 * i, 0.8) for i in range(20000)]) == 20000 and pkg.iterations() <= 64 and time.perf_counter() - t0 < 0.4)(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
