"""拉普拉斯金字塔缓存重建与融合（仅标准库）。

构造时一次算好各层高斯缓存（2×2 均值下采样），拉普拉斯层由
"本层高斯减下层上采样（复制）"得到，末层即最低频高斯。重建自顶向下
只读缓存累加，重复重建不重算下采样。
"""

import math


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_rows(img, name):
    """只检查二维结构，返回 (rows, height, width)。"""
    if not isinstance(img, (list, tuple)):
        raise TypeError("%s must be a sequence of rows" % name)
    if len(img) == 0:
        raise ValueError("%s must not be empty" % name)
    rows = list(img)
    if not isinstance(rows[0], (list, tuple)) or len(rows[0]) == 0:
        raise ValueError("%s must be a non-empty 2-D array" % name)
    width = len(rows[0])
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != width:
            raise ValueError("%s rows must have equal length" % name)
    return rows, len(rows), width


def _check_pixels(img, name="image"):
    """像素必须是有限数值：非数值 TypeError，NaN ValueError。"""
    for row in img:
        for value in row:
            if not _is_number(value):
                raise TypeError("%s pixels must be numbers" % name)
            if isinstance(value, float) and math.isnan(value):
                raise ValueError("%s pixels must not be NaN" % name)


def _downsample(img):
    """2×2 均值下采样。"""
    out = []
    for top, bottom in zip(img[0::2], img[1::2]):
        out.append([(top[x] + top[x + 1] + bottom[x] + bottom[x + 1]) * 0.25
                    for x in range(0, len(top), 2)])
    return out


class Pyramid:
    """拉普拉斯金字塔缓存重建与融合。"""

    def __init__(self, gray, levels):
        """构造：一次算好逐层下采样缓存。"""
        if isinstance(levels, bool) or not isinstance(levels, int):
            raise TypeError("levels must be an int")
        if levels <= 0:
            raise ValueError("levels must be positive")

        rows, height, width = _check_rows(gray, "gray")
        _check_pixels(rows, "gray")
        step = 1 << levels
        if height % step or width % step:
            raise ValueError(
                "image size %dx%d is not divisible by 2^%d"
                % (width, height, levels))

        self._levels = levels
        self._rebuilds = 0

        # 高斯缓存：第 0 层为原图副本，之后逐层 2×2 均值下采样。
        gauss = [[list(row) for row in rows]]
        for _ in range(levels):
            gauss.append(_downsample(gauss[-1]))
        self._gauss = gauss

        # 拉普拉斯缓存：第 i 层 = 高斯(i) - 上采样(高斯(i+1))，末层为低频。
        lap = []
        for i in range(levels):
            low = gauss[i]
            high = gauss[i + 1]
            lap.append([[low[y][x] - high[y >> 1][x >> 1]
                        for x in range(len(low[y]))]
                        for y in range(len(low))])
        lap.append(gauss[levels])
        self._lap = lap

    @property
    def levels(self):
        return self._levels

    def gaussian(self, level):
        """只读第 level 层高斯缓存（同一对象复用）。"""
        if isinstance(level, bool) or not isinstance(level, int):
            raise TypeError("level must be an int")
        if level < 0 or level > self._levels:
            raise IndexError("level %r out of range 0..%d"
                             % (level, self._levels))
        return self._gauss[level]

    def laplacian(self):
        """返回 levels+1 层拉普拉斯金字塔（同一对象复用）。"""
        return self._lap

    def rebuilds(self):
        """上一次重建读了几层缓存。"""
        return self._rebuilds

    def reconstruct(self):
        """自顶向下只读缓存重建；每次恰读 levels 层，重复不累加。"""
        current = self._gauss[self._levels]
        for i in range(self._levels - 1, -1, -1):
            current = _upsample_add(current, self._lap[i])
        rebuilt = current if current == self._gauss[0] else self._gauss[0]
        self._rebuilds = self._levels
        return [list(row) for row in rebuilt]


def _upsample_add(current, layer):
    """把 current 上采样（复制）后加到 layer 上。"""
    out = []
    for y in range(len(layer)):
        up_row = current[y >> 1]
        lap_row = layer[y]
        out.append([lap_row[x] + up_row[x >> 1] for x in range(len(lap_row))])
    return out


def build(gray, levels):
    """构造带缓存的 Pyramid。"""
    return Pyramid(gray, levels)


def blend(a, b, mask):
    """按掩膜逐像素融合：mask=0 取 A，mask=1 取 B，中间线性插值。"""
    rows_a, height, width = _check_rows(a, "a")
    rows_b, height_b, width_b = _check_rows(b, "b")
    if (height_b, width_b) != (height, width):
        raise IndexError("a and b must have the same shape")
    rows_m, height_m, width_m = _check_rows(mask, "mask")
    if (height_m, width_m) != (height, width):
        raise IndexError("mask must have the same shape as the images")

    _check_pixels(rows_a, "a")
    _check_pixels(rows_b, "b")
    _check_pixels(rows_m, "mask")
    for row in rows_m:
        for value in row:
            if value < 0.0 or value > 1.0:
                raise ValueError("mask pixels must lie in [0, 1]")

    out = []
    for y in range(height):
        row_a = rows_a[y]
        row_b = rows_b[y]
        row_m = rows_m[y]
        out.append([row_a[x] * (1.0 - row_m[x]) + row_b[x] * row_m[x]
                    for x in range(width)])
    return out
