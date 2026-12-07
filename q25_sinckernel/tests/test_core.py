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
BIGSIG = [float((i * 7) % 13) * 0.125 for i in range(20000)]


CASES = [
    ("核表逐位回文", lambda: pkg.kernel(0.7, 15, 5.0) == list(reversed(pkg.kernel(0.7, 15, 5.0))) and pkg.kernel(1.0, 33, 8.6) == list(reversed(pkg.kernel(1.0, 33, 8.6)))),
    ("增益与核表逐位一致", lambda: pkg.gain_at(0.5) == math.fsum(pkg.kernel(0.5, 33, 8.6)) and pkg.gain_at(2.0) == math.fsum(pkg.kernel(1.0, 33, 8.6)) and pkg.gain_at(1.0) == math.fsum(pkg.kernel(1.0, 33, 8.6))),
    ("核表归一与单抽头", lambda: abs(math.fsum(pkg.kernel(0.9, 33, 8.6)) - 1.0) <= 1e-15 and pkg.kernel(1.0, 1, 0.0) == [1.0] and pkg.kernel(0.25, 1, 8.6) == [1.0]),
    ("无窗时退化为纯 sinc", lambda: abs(pkg.kernel(0.5, 5, 0.0)[2] - 1.0 / (1.0 + 4.0 / math.pi)) <= 1e-12 and abs(pkg.kernel(0.5, 5, 0.0)[1] - (2.0 / math.pi) / (1.0 + 4.0 / math.pi)) <= 1e-12),
    ("分相表规模与首行", lambda: (lambda t: len(t) == 16 and all(len(r) == 33 for r in t) and t[0] == pkg.kernel(1.0, 33, 8.6) and t[8] != t[0] and all(abs(math.fsum(r) - 1.0) <= 1e-15 for r in t))(pkg.polyphase(1.0, 33, 8.6, 16))),
    ("分相索引只看相对相位", lambda: pkg.phase_of(2.25, 512) == pkg.phase_of(7.25, 512) and pkg.phase_of(2.25, 512) == 128 and pkg.phase_of(3.0, 512) == 0 and pkg.phase_of(-0.25, 512) == 384 and all(0 <= pkg.phase_of(x, 64) < 64 for x in (0.1, 1.9, -3.7, 8.0))),
    ("单样本与整段都只读一相", lambda: (lambda: (pkg.sample_at(SIG, 1.5, 3), pkg.sample_at(SIG, 1.5, 4), pkg.sample_at(SIG, 2.0, 5), pkg.phases_touched())[3] == 1)() and (lambda: (pkg.resample(SIG, 2.0), pkg.resample(SIG, 0.5), pkg.phases_touched())[2] == 1)()),
    ("单样本与整体逐位一致", lambda: (lambda r: len(r) == 12 and all(pkg.sample_at(SIG, 1.5, j) == r[j] for j in range(12)))(pkg.resample(SIG, 1.5))),
    ("常数输入逐位保真", lambda: pkg.resample([1.0] * 8, 2.0) == [1.0] * 16 and pkg.resample([1.0] * 8, 0.5) == [1.0] * 4 and pkg.resample([0.25] * 8, 1.5) == [0.25] * 12),
    ("比例一恒等与输出长度", lambda: pkg.resample(SIG, 1.0) == SIG and pkg.sample_at(SIG, 1.0, 5) == SIG[5] and len(pkg.resample([1.0] * 10, 1.5)) == 15 and len(pkg.resample([1.0] * 3, 0.5)) == 2 and pkg.resample([], 3.0) == []),
    ("冲激峰值位置对齐", lambda: len(pkg.resample(IMP, 2.0)) == 34 and argmax(pkg.resample(IMP, 2.0)) == 16),
    ("抽头类型与取值非法", lambda: raises(lambda: pkg.kernel(0.9, 33.0, 8.6), "TypeError") and raises(lambda: pkg.kernel(0.9, True, 8.6), "TypeError") and raises(lambda: pkg.kernel(0.9, 0, 8.6), "ValueError") and raises(lambda: pkg.kernel(0.9, 4, 8.6), "ValueError") and not raises(lambda: pkg.kernel(0.9, 33.0, 8.6), "ValueError")),
    ("截止频率与窗参数越界", lambda: raises(lambda: pkg.kernel(0.0, 33, 8.6), "ValueError") and raises(lambda: pkg.kernel(1.01, 33, 8.6), "ValueError") and raises(lambda: pkg.kernel(0.9, 33, -1.0), "ValueError") and raises(lambda: pkg.polyphase(0.9, 33, 8.6, 0), "ValueError") and raises(lambda: pkg.phase_of(0.5, 0), "ValueError")),
    ("样本与比例非法", lambda: raises(lambda: pkg.resample(5.0, 1.0), "TypeError") and raises(lambda: pkg.resample("abc", 1.0), "TypeError") and raises(lambda: pkg.resample([1.0, float("nan")], 1.0), "ValueError") and raises(lambda: pkg.resample(SIG, 0.0), "ValueError") and raises(lambda: pkg.resample(SIG, float("nan")), "ValueError") and not raises(lambda: pkg.resample(5.0, 1.0), "ValueError")),
    ("性能：三万输出样本", lambda: (lambda t0: len(pkg.resample(BIGSIG, 1.5)) == 30000 and time.perf_counter() - t0 < 0.4)(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
