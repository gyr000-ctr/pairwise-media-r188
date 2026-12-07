import math
import time

import pytest

import q25_pyramid as pkg


def raises(fn, kind):
    table = {"TypeError": TypeError, "ValueError": ValueError, "IndexError": IndexError}
    try:
        fn()
    except Exception as exc:
        return isinstance(exc, table[kind])
    return False


def close(a, b, eps=1e-9):
    return len(a) == len(b) and all(
        len(ra) == len(rb) and all(abs(u - v) <= eps for u, v in zip(ra, rb))
        for ra, rb in zip(a, b))


def mean(img):
    flat = [v for row in img for v in row]
    return sum(flat) / float(len(flat))


IMG = [[1.0, 2.0, 3.0, 4.0],
       [5.0, 6.0, 7.0, 8.0],
       [9.0, 10.0, 11.0, 12.0],
       [13.0, 14.0, 15.0, 16.0]]
IMG2 = [list(reversed(r)) for r in IMG]
IMG6 = [[float(i + j) for i in range(6)] for j in range(6)]
NANIMG = [[1.0, 2.0], [3.0, float("nan")]]
SMALL = [[1.0, 2.0], [3.0, 4.0]]
ZERO = [[0.0] * 4 for _ in range(4)]
ONE = [[1.0] * 4 for _ in range(4)]
HALF = [[0.5] * 4 for _ in range(4)]
BIG = [[1.5] * 4 for _ in range(4)]
NEG = [[-0.1] * 4 for _ in range(4)]
NANM = [[0.5] * 4 for _ in range(4)]
NANM[0][0] = float("nan")
CONST = [[7.0] * 4 for _ in range(4)]
C0 = [[0.0] * 4 for _ in range(4)]
C1 = [[0.0, 0.0], [0.0, 0.0]]


CASES = [
    ("层数与尺寸逐层减半", lambda: (lambda p: (len(p), len(p[1]), len(p[1][0]), len(p[2]), len(p[2][0])))(pkg.build(IMG, 2)) == (3, 2, 2, 1, 1) and len(pkg.build(IMG, 1)) == 2),
    ("重建与原始逐位相等", lambda: pkg.reconstruct(pkg.build(IMG, 2)) == IMG and pkg.reconstruct(pkg.build(IMG6, 1)) == IMG6),
    ("单层重建逐位相等", lambda: pkg.reconstruct(pkg.build(IMG, 1)) == IMG),
    ("顶层恰为全局均值", lambda: pkg.build(IMG, 2)[2] == [[8.5]] and pkg.build(IMG, 1)[1] == [[3.5, 5.5], [11.5, 13.5]]),
    ("残差 DC 守恒", lambda: (lambda p: abs(mean(p[0]) + mean(p[1]) + mean(p[2]) - mean(IMG)) <= 1e-12)(pkg.build(IMG, 2)) and (lambda p: abs(mean(p[0]) + mean(p[1]) - mean(IMG6)) <= 1e-12)(pkg.build(IMG6, 1))),
    ("常数图残差恰为零", lambda: (lambda p: p[0] == C0 and p[1] == C1 and p[2] == [[7.0]])(pkg.build(CONST, 2))),
    ("手工金字塔可重建", lambda: pkg.reconstruct([[[-1.5, -0.5], [0.5, 1.5]], [[2.5]]]) == [[1.0, 2.0], [3.0, 4.0]] and pkg.reconstruct([pkg.build(IMG, 2)[1], [[8.5]]]) == [[3.5, 5.5], [11.5, 13.5]]),
    ("全零掩膜逐位取 A", lambda: pkg.blend(IMG, IMG2, ZERO) == IMG),
    ("全一掩膜逐位取 B", lambda: pkg.blend(IMG, IMG2, ONE) == IMG2),
    ("半掩膜逐位均值", lambda: pkg.blend(IMG, IMG2, HALF) == [[(u + v) / 2.0 for u, v in zip(ra, rb)] for ra, rb in zip(IMG, IMG2)] and pkg.blend(IMG, IMG, HALF) == IMG),
    ("掩膜越界抛 ValueError", lambda: raises(lambda: pkg.blend(IMG, IMG2, BIG), "ValueError") and raises(lambda: pkg.blend(IMG, IMG2, NEG), "ValueError") and raises(lambda: pkg.blend(IMG, IMG2, NANM), "ValueError")),
    ("形状不一致抛 IndexError", lambda: raises(lambda: pkg.blend(IMG, SMALL, ZERO), "IndexError") and raises(lambda: pkg.blend(IMG, IMG2, SMALL), "IndexError") and not raises(lambda: pkg.blend(IMG, SMALL, ZERO), "ValueError")),
    ("层数类型与取值非法", lambda: raises(lambda: pkg.build(IMG, 0), "ValueError") and raises(lambda: pkg.build(IMG, -2), "ValueError") and raises(lambda: pkg.build(IMG, 2.0), "TypeError") and raises(lambda: pkg.build(IMG, True), "TypeError")),
    ("尺寸不可整除与空图", lambda: raises(lambda: pkg.build(IMG6, 2), "ValueError") and raises(lambda: pkg.build(IMG, 3), "ValueError") and raises(lambda: pkg.build([], 1), "ValueError") and raises(lambda: pkg.build([[1.0, 2.0], [3.0]], 1), "ValueError")),
    ("结构与像素非法", lambda: raises(lambda: pkg.reconstruct([]), "ValueError") and raises(lambda: pkg.reconstruct([IMG, [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]]), "IndexError") and raises(lambda: pkg.build(NANIMG, 1), "ValueError") and raises(lambda: pkg.build([["1.0"]], 1), "TypeError")),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
