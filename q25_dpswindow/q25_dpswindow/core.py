"""战斗日志滑窗 DPS 统计（事件队列 + 滚动累加 + 摊销查询，仅标准库）。

实现要点
--------
* 事件按非递减时间追加到 ``_times`` / ``_dmgs`` 两个平行列表。
* 查询维护两个只前进的指针：``_hi`` 纳入时间 <= t 的事件，
  ``_lo`` 滑出时间 <= t-window 的事件；每次查询只移动指针并增减
  滚动和，绝不整表重扫，故 4 万次查询是摊销 O(1)。
* 滚动和用精确整数累加器：有限浮点都是二进制有理数，统一按
  2^-1074 的单位移位成整数后相加，滑入/滑出是同一定点数的加减，
  永远不产生舍入漂移，结果与 ``math.fsum`` 窗口和逐位一致。
* 峰值在每次追加时用独立的摊销指针复算该事件时刻的窗口和，
  与各事件时刻的 DPS 严格对齐。
* 事件与查询共用一个非递减水位：查询更新水位，事件不得早于水位；
  事件自身也须非递减。回退查询走 ``math.fsum`` 重扫一次并计一次数。
"""

import math
from bisect import bisect_right

__all__ = ["DpsWindow"]

# 最小非零浮点是 2^-1074；任何有限浮点都可写成 m * 2^-1074（m 为整数）。
_FIXED_EXP = 1074


def _to_fixed(value):
    """把有限浮点精确转成 2^-1074 为单位的整数（无任何舍入）。"""
    num, den = value.as_integer_ratio()  # den 为 2 的幂
    return num << (_FIXED_EXP - (den.bit_length() - 1))


def _finite_number(value, what):
    """校验为有限实数并返回 float；bool 视为非数值。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{what} 必须是实数")
    try:
        number = float(value)
    except OverflowError:  # 超出浮点范围的巨大整数
        raise ValueError(f"{what} 必须有限") from None
    if not math.isfinite(number):
        raise ValueError(f"{what} 必须有限")
    return number


def _fixed_to_dps(acc, window):
    """定点整数和 ÷ 窗口长度：先把 2^-1074 单位的整数截到可转浮点的规模。"""
    if not acc:
        return 0.0
    shift = acc.bit_length() - 1000
    if shift > 0:
        # 保留高位约 1000 位再转浮点；截掉低位的相对误差 < 2^-999。
        acc >>= shift
    else:
        shift = 0
    try:
        scaled = math.ldexp(float(acc), shift - _FIXED_EXP)
    except OverflowError:  # 真值已超出浮点范围，饱和为 inf
        return math.inf
    return scaled / window


class DpsWindow:
    """战斗日志滑窗 DPS 统计"""

    def __init__(self, window):
        """构造：窗口长度"""
        window = _finite_number(window, "window")
        if window <= 0.0:
            raise ValueError("window 必须为正")
        self._window = window
        self.reset()

    # ------------------------------------------------------------------ 事件

    def add(self, t, dmg):
        """追加一条伤害事件"""
        t = _finite_number(t, "time")
        if t < 0.0:
            raise ValueError("time 必须非负")
        dmg = _finite_number(dmg, "damage")
        if dmg < 0.0:
            raise ValueError("dmg 必须非负")

        watermark = self._watermark
        if watermark is not None and t < watermark:
            raise IndexError("事件时间不能回退")
        if self._last_event is not None and t < self._last_event:
            raise IndexError("事件时间不能回退")

        self._times.append(t)
        self._dmgs.append(dmg)
        self._fixed.append(_to_fixed(dmg))
        self._last_event = t

        # 事件时刻的 DPS 只依赖事件队列，用独立的摊销指针维护峰值：
        # 先并入新事件，再让左指针滑过窗口左端。新事件必然落在
        # (t-window, t] 内（window > 0），不会被误滑出。
        fixed = self._fixed
        self._peak_acc += fixed[-1]
        left = t - self._window
        peak_lo = self._peak_lo
        end = len(fixed)
        while peak_lo < end and self._times[peak_lo] <= left:
            self._peak_acc -= fixed[peak_lo]
            peak_lo += 1
        self._peak_lo = peak_lo

        moment = _fixed_to_dps(self._peak_acc, self._window)
        if moment > self._peak:
            self._peak = moment

    # ------------------------------------------------------------------ 查询

    def dps(self, t):
        """时刻 t 的滑窗 DPS"""
        t = _finite_number(t, "time")
        if t < 0.0:
            raise ValueError("time 必须非负")

        watermark = self._watermark
        if watermark is not None and t < watermark:
            # 回退查询：允许整表重扫一次并计数；前进指针保持不动。
            self._rescans += 1
            lo = bisect_right(self._times, t - self._window)
            hi = bisect_right(self._times, t)
            try:
                total = math.fsum(self._dmgs[lo:hi])
            except OverflowError:  # 中间和超出浮点范围
                total = math.inf
            return total / self._window

        # 非递减查询：只前进队首/队尾指针并增减滚动和。
        times = self._times
        fixed = self._fixed
        end = len(fixed)

        hi = self._hi
        acc = self._acc
        while hi < end and times[hi] <= t:
            acc += fixed[hi]
            hi += 1
        self._acc = acc
        self._hi = hi

        lo = self._lo
        left = t - self._window
        while lo < hi and times[lo] <= left:
            acc -= fixed[lo]
            lo += 1
        self._acc = acc
        self._lo = lo

        self._watermark = t
        return _fixed_to_dps(acc, self._window)

    def peak(self):
        """历史峰值 DPS"""
        return self._peak

    def rescans(self):
        """累计整表重扫次数"""
        return self._rescans

    def reset(self):
        """清空历史"""
        self._times = []
        self._dmgs = []
        self._fixed = []
        self._lo = 0             # 查询窗口左端之后的首个事件下标
        self._hi = 0             # 已纳入查询滚动和的事件数
        self._acc = 0            # 查询滚动和（2^-1074 为单位）
        self._peak_lo = 0        # 峰值扫描的左端
        self._peak_acc = 0       # 峰值滚动和（2^-1074 为单位）
        self._peak = 0.0
        self._last_event = None  # 事件时间水位（事件自身非递减）
        self._watermark = None   # 查询水位：事件不得早于最近的查询时刻
        self._rescans = 0
