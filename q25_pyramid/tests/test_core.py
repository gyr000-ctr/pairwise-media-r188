import math
import time

import pytest

import q25_pyramid as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def close(a, b, eps=1e-9):
    return len(a) == len(b) and all(
        len(ra) == len(rb) and all(abs(u - v) <= eps for u, v in zip(ra, rb))
        for ra, rb in zip(a, b))


IMG = [[1.0, 2.0, 3.0, 4.0],
       [5.0, 6.0, 7.0, 8.0],
       [9.0, 10.0, 11.0, 12.0],
       [13.0, 14.0, 15.0, 16.0]]
IMG2 = [list(reversed(r)) for r in IMG]
NANIMG = [[1.0, 2.0], [3.0, float("nan")]]
IMG6 = [[float(i + j) for i in range(6)] for j in range(6)]
ZERO = [[0.0] * 4 for _ in range(4)]
ONE = [[1.0] * 4 for _ in range(4)]
HALF = [[0.5] * 4 for _ in range(4)]
BIG = [[1.5] * 4 for _ in range(4)]
NEG = [[-0.1] * 4 for _ in range(4)]
SMALL = [[1.0, 2.0], [3.0, 4.0]]


CASES = [
    ("层数为 levels 加一", lambda: len(pkg.build(IMG, 2)) == 3 and len(pkg.build(IMG, 1)) == 2),
    ("尺寸逐层减半", lambda: ((lambda p: (len(p[1]), len(p[1][0]), len(p[2]), len(p[2][0])))(pkg.build(IMG, 2))) == (2, 2, 1, 1)),
    ("重建与原始逐像素一致", lambda: close(pkg.reconstruct(pkg.build(IMG, 2)), IMG)),
    ("单层重建", lambda: close(pkg.reconstruct(pkg.build(IMG, 1)), IMG)),
    ("顶层为全局均值", lambda: close(pkg.build(IMG, 2)[2], [[8.5]])),
    ("层数非正报错", lambda: bad(lambda: pkg.build(IMG, 0)) and bad(lambda: pkg.build(IMG, -2)) and bad(lambda: pkg.build(IMG, True))),
    ("尺寸不可整除报错", lambda: bad(lambda: pkg.build(IMG6, 2)) and bad(lambda: pkg.build(IMG, 3))),
    ("空图与非矩形报错", lambda: bad(lambda: pkg.build([], 1)) and bad(lambda: pkg.build([[1.0, 2.0], [3.0]], 1))),
    ("像素非有限报错", lambda: bad(lambda: pkg.build(NANIMG, 1))),
    ("非法金字塔结构", lambda: bad(lambda: pkg.reconstruct([])) and bad(lambda: pkg.reconstruct([IMG, [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]]))),
    ("全零掩膜取 A", lambda: close(pkg.blend(IMG, IMG2, ZERO), IMG)),
    ("全一掩膜取 B", lambda: close(pkg.blend(IMG, IMG2, ONE), IMG2)),
    ("半掩膜取均值", lambda: close(pkg.blend(IMG, IMG2, HALF), [[(u + v) / 2.0 for u, v in zip(ra, rb)] for ra, rb in zip(IMG, IMG2)])),
    ("掩膜越界报错", lambda: bad(lambda: pkg.blend(IMG, IMG2, BIG)) and bad(lambda: pkg.blend(IMG, IMG2, NEG))),
    ("尺寸不一致报错", lambda: bad(lambda: pkg.blend(IMG, SMALL, ZERO)) and bad(lambda: pkg.blend(IMG, IMG2, SMALL))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
