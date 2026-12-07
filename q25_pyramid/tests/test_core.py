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
IMG64 = [[float((i * 7 + j * 3) % 11) for i in range(64)] for j in range(64)]


CASES = [
    ("层数与尺寸逐层减半", lambda: (lambda p: (len(p.laplacian()), len(p.gaussian(1)), len(p.gaussian(1)[0]), len(p.gaussian(2)), len(p.gaussian(2)[0]), len(pkg.build(IMG, 1).laplacian())))(pkg.build(IMG, 2)) == (3, 2, 2, 1, 1, 2)),
    ("重建与原始逐位相等", lambda: (lambda p: p.reconstruct() == IMG and p.reconstruct() == IMG and pkg.build(IMG6, 1).reconstruct() == IMG6)(pkg.build(IMG, 2))),
    ("顶层恰为全局均值", lambda: pkg.build(IMG, 2).laplacian()[2] == [[8.5]] and pkg.build(IMG, 1).laplacian()[1] == [[3.5, 5.5], [11.5, 13.5]]),
    ("残差 DC 守恒", lambda: (lambda p: abs(mean(p.laplacian()[0]) + mean(p.laplacian()[1]) + mean(p.laplacian()[2]) - mean(IMG)) <= 1e-12)(pkg.build(IMG, 2)) and (lambda p: abs(mean(p.laplacian()[0]) + mean(p.laplacian()[1]) - mean(IMG6)) <= 1e-12)(pkg.build(IMG6, 1))),
    ("常数图残差恰为零", lambda: (lambda p: p.laplacian()[0] == C0 and p.laplacian()[1] == C1 and p.laplacian()[2] == [[7.0]])(pkg.build(CONST, 2))),
    ("逐层缓存内容与对象复用", lambda: (lambda p: p.gaussian(0) == IMG and p.gaussian(2) == [[8.5]] and p.gaussian(1) == [[3.5, 5.5], [11.5, 13.5]] and p.gaussian(1) is p.gaussian(1) and p.laplacian() is p.laplacian() and p.laplacian()[0] == [[IMG[y][x] - (p.gaussian(1)[y // 2][x // 2]) for x in range(4)] for y in range(4)])(pkg.build(IMG, 2))),
    ("重建只读缓存且层数吻合", lambda: (lambda p: (p.rebuilds() == 0, p.reconstruct() == IMG, p.rebuilds() == 2, p.reconstruct() == IMG, p.rebuilds() == 2, p.laplacian()[2] == [[8.5]])[0:] == (True, True, True, True, True, True))(pkg.build(IMG, 2)) and (lambda p: (p.reconstruct(), p.rebuilds())[1] == 1)(pkg.build(IMG, 1))),
    ("全零掩膜逐位取 A", lambda: pkg.blend(IMG, IMG2, ZERO) == IMG),
    ("全一掩膜逐位取 B", lambda: pkg.blend(IMG, IMG2, ONE) == IMG2),
    ("半掩膜逐位均值", lambda: pkg.blend(IMG, IMG2, HALF) == [[(u + v) / 2.0 for u, v in zip(ra, rb)] for ra, rb in zip(IMG, IMG2)] and pkg.blend(IMG, IMG, HALF) == IMG),
    ("掩膜越界抛 ValueError", lambda: raises(lambda: pkg.blend(IMG, IMG2, BIG), "ValueError") and raises(lambda: pkg.blend(IMG, IMG2, NEG), "ValueError") and raises(lambda: pkg.blend(IMG, IMG2, NANM), "ValueError")),
    ("形状不一致抛 IndexError", lambda: raises(lambda: pkg.blend(IMG, SMALL, ZERO), "IndexError") and raises(lambda: pkg.blend(IMG, IMG2, SMALL), "IndexError") and not raises(lambda: pkg.blend(IMG, SMALL, ZERO), "ValueError")),
    ("层数类型与取值非法", lambda: raises(lambda: pkg.build(IMG, 0), "ValueError") and raises(lambda: pkg.build(IMG, -2), "ValueError") and raises(lambda: pkg.build(IMG, 2.0), "TypeError") and raises(lambda: pkg.build(IMG, True), "TypeError") and raises(lambda: pkg.build(IMG, 3), "ValueError")),
    ("空图与像素非法", lambda: raises(lambda: pkg.build([], 1), "ValueError") and raises(lambda: pkg.build([[1.0, 2.0], [3.0]], 1), "ValueError") and raises(lambda: pkg.build(NANIMG, 1), "ValueError") and raises(lambda: pkg.build([["1.0"]], 1), "TypeError") and raises(lambda: pkg.build(IMG, 1).gaussian(3), "IndexError")),
    ("性能：重建加取层四百轮", lambda: (lambda t0: (lambda p: all(p.reconstruct() for _ in range(400)) and all(p.gaussian(i) for i in range(7) for _ in range(400)) and p.rebuilds() == 6 and time.perf_counter() - t0 < 0.4)(pkg.build(IMG64, 6)))(time.perf_counter())),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
