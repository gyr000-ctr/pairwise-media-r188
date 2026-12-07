import math
import time

import pytest

import q25_sinckernel as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def close_seq(a, b, eps=1e-9):
    return len(a) == len(b) and all(abs(x - y) <= eps for x, y in zip(a, b))


def const(n, v):
    return [v] * n


def argmax(seq):
    best = 0
    for i, v in enumerate(seq):
        if v > seq[best]:
            best = i
    return best


SIG = [0.0, 1.0, 0.5, -0.25, 0.75, -0.5, 0.125, 0.9]
IMP = [0.0] * 8 + [1.0] + [0.0] * 8


CASES = [
    ("核长度与归一化", lambda: len(pkg.kernel(0.9, 33, 8.6)) == 33 and abs(math.fsum(pkg.kernel(0.9, 33, 8.6)) - 1.0) <= 1e-12),
    ("核关于中心偶对称", lambda: close_seq(pkg.kernel(0.9, 33, 8.6), list(reversed(pkg.kernel(0.9, 33, 8.6))), 1e-15)),
    ("无窗时退化为纯 sinc", lambda: abs(pkg.kernel(0.5, 5, 0.0)[2] - 1.0 / (1.0 + 4.0 / math.pi)) <= 1e-12 and abs(pkg.kernel(0.5, 5, 0.0)[1] - (2.0 / math.pi) / (1.0 + 4.0 / math.pi)) <= 1e-12),
    ("单抽头核恒为一", lambda: pkg.kernel(1.0, 1, 0.0) == [1.0] and pkg.kernel(0.25, 1, 8.6) == [1.0]),
    ("直流增益恒为一", lambda: all(abs(pkg.gain_at(r) - 1.0) <= 1e-9 for r in (0.25, 0.5, 1.0, 2.0, 4.0))),
    ("比例一逐样本恒等", lambda: close_seq(pkg.resample(SIG, 1.0), SIG)),
    ("常数上采样保持", lambda: close_seq(pkg.resample(const(64, 1.0), 2.0), const(128, 1.0))),
    ("常数下采样保持", lambda: close_seq(pkg.resample(const(64, 0.25), 0.25), const(16, 0.25))),
    ("输出长度四舍五入", lambda: len(pkg.resample(const(10, 1.0), 1.5)) == 15 and len(pkg.resample(const(7, 1.0), 0.5)) == 4 and len(pkg.resample(const(3, 1.0), 0.5)) == 2),
    ("空输入返回空表", lambda: pkg.resample([], 3.0) == [] and pkg.resample([], 0.5) == []),
    ("冲激峰值位置对齐", lambda: len(pkg.resample(IMP, 2.0)) == 34 and argmax(pkg.resample(IMP, 2.0)) == 16),
    ("非法抽头数", lambda: bad(lambda: pkg.kernel(0.9, 0, 8.6)) and bad(lambda: pkg.kernel(0.9, -3, 8.6)) and bad(lambda: pkg.kernel(0.9, 4, 8.6))),
    ("截止频率越界", lambda: bad(lambda: pkg.kernel(0.0, 33, 8.6)) and bad(lambda: pkg.kernel(1.01, 33, 8.6)) and bad(lambda: pkg.kernel(-0.5, 33, 8.6))),
    ("非法窗参数与非有限截止", lambda: bad(lambda: pkg.kernel(0.9, 33, -1.0)) and bad(lambda: pkg.kernel(float("nan"), 33, 8.6)) and bad(lambda: pkg.kernel(float("inf"), 33, 8.6))),
    ("非法比例与非有限样本", lambda: bad(lambda: pkg.resample(SIG, 0.0)) and bad(lambda: pkg.resample(SIG, -2.0)) and bad(lambda: pkg.resample([1.0, float("nan")], 1.0))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
