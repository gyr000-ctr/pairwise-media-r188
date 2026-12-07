import math
import time

import pytest

import q25_sinckernel as pkg


def raises(fn, kind):
    table = {"TypeError": TypeError, "ValueError": ValueError, "IndexError": IndexError}
    try:
        fn()
    except Exception as exc:
        return isinstance(exc, table[kind])
    return False


def close_seq(a, b, eps=1e-9):
    return len(a) == len(b) and all(abs(x - y) <= eps for x, y in zip(a, b))


def argmax(seq):
    best = 0
    for i, v in enumerate(seq):
        if v > seq[best]:
            best = i
    return best


SIG = [0.0, 1.0, 0.5, -0.25, 0.75, -0.5, 0.125, 0.9]
IMP = [0.0] * 8 + [1.0] + [0.0] * 8


CASES = [
    ("核表逐位回文", lambda: pkg.kernel(0.7, 15, 5.0) == list(reversed(pkg.kernel(0.7, 15, 5.0))) and pkg.kernel(1.0, 33, 8.6) == list(reversed(pkg.kernel(1.0, 33, 8.6)))),
    ("增益与核表逐位一致", lambda: pkg.gain_at(0.5) == math.fsum(pkg.kernel(0.5, 33, 8.6)) and pkg.gain_at(2.0) == math.fsum(pkg.kernel(1.0, 33, 8.6)) and pkg.gain_at(1.0) == math.fsum(pkg.kernel(1.0, 33, 8.6))),
    ("核表归一与单抽头", lambda: abs(math.fsum(pkg.kernel(0.9, 33, 8.6)) - 1.0) <= 1e-15 and pkg.kernel(1.0, 1, 0.0) == [1.0] and pkg.kernel(0.25, 1, 8.6) == [1.0]),
    ("无窗时退化为纯 sinc", lambda: abs(pkg.kernel(0.5, 5, 0.0)[2] - 1.0 / (1.0 + 4.0 / math.pi)) <= 1e-12 and abs(pkg.kernel(0.5, 5, 0.0)[1] - (2.0 / math.pi) / (1.0 + 4.0 / math.pi)) <= 1e-12),
    ("常数输入逐位保真", lambda: pkg.resample([1.0] * 8, 2.0) == [1.0] * 16 and pkg.resample([1.0] * 8, 0.5) == [1.0] * 4 and pkg.resample([0.25] * 8, 1.5) == [0.25] * 12),
    ("比例一逐位恒等", lambda: pkg.resample(SIG, 1.0) == SIG and pkg.resample([0.0] * 4, 1.0) == [0.0] * 4),
    ("输出长度四舍五入", lambda: len(pkg.resample([1.0] * 10, 1.5)) == 15 and len(pkg.resample([1.0] * 7, 0.5)) == 4 and len(pkg.resample([1.0] * 3, 0.5)) == 2),
    ("空输入返回空表", lambda: pkg.resample([], 3.0) == [] and pkg.resample([], 0.5) == []),
    ("冲激峰值位置对齐", lambda: len(pkg.resample(IMP, 2.0)) == 34 and argmax(pkg.resample(IMP, 2.0)) == 16),
    ("抽头类型非法抛 TypeError", lambda: raises(lambda: pkg.kernel(0.9, 33.0, 8.6), "TypeError") and raises(lambda: pkg.kernel(0.9, True, 8.6), "TypeError") and not raises(lambda: pkg.kernel(0.9, 33.0, 8.6), "ValueError")),
    ("抽头取值非法抛 ValueError", lambda: raises(lambda: pkg.kernel(0.9, 0, 8.6), "ValueError") and raises(lambda: pkg.kernel(0.9, -3, 8.6), "ValueError") and raises(lambda: pkg.kernel(0.9, 4, 8.6), "ValueError")),
    ("截止频率与窗参数越界", lambda: raises(lambda: pkg.kernel(0.0, 33, 8.6), "ValueError") and raises(lambda: pkg.kernel(1.01, 33, 8.6), "ValueError") and raises(lambda: pkg.kernel(0.9, 33, -1.0), "ValueError")),
    ("样本序列类型非法", lambda: raises(lambda: pkg.resample(5.0, 1.0), "TypeError") and raises(lambda: pkg.resample("abc", 1.0), "TypeError") and raises(lambda: pkg.resample(None, 1.0), "TypeError")),
    ("比例非法抛 ValueError", lambda: raises(lambda: pkg.resample(SIG, 0.0), "ValueError") and raises(lambda: pkg.resample(SIG, -2.0), "ValueError") and raises(lambda: pkg.resample(SIG, float("nan")), "ValueError")),
    ("样本非有限抛 ValueError", lambda: raises(lambda: pkg.resample([1.0, float("nan")], 1.0), "ValueError") and raises(lambda: pkg.resample([float("inf")], 2.0), "ValueError") and raises(lambda: pkg.gain_at(float("inf")), "ValueError")),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
