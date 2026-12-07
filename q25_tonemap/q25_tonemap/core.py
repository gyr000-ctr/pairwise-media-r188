"""参数化 ACES 曲线族与牛顿反解（仅使用 Python 标准库）。

曲线族::

    f(x) = r(x) / r(1) * white,  r(x) = (x(2.51x + 0.03)) / (x(2.43x + 0.59) + 0.14)

f 不钳位、严格单调、f(0)=0、f(1)=white。反解只使用带保护的牛顿迭代，
不做解析求根、不建 LUT。
"""

import math

# r(1)：与题面参考表达式保持完全相同的运算顺序，保证逐位一致
_R1 = (1.0 * (2.51 * 1.0 + 0.03)) / (1.0 * (2.43 * 1.0 + 0.59) + 0.14)

# r 的上渐近线 2.51/2.43；f 的可解上界 = white * _LIMIT_COEF
_LIMIT_COEF = (2.51 / 2.43) / _R1

# 单链累计步数上限（三通道之和）
_BUDGET = 64

# 最近一次求解调用的累计牛顿步数
_iter_count = 0


def _raw(x):
    """ACES (Narkowicz) 有理式 r(x)。"""
    return (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)


def _check_scalar(value, name):
    """数值标量校验：非数值（含 bool）抛 TypeError，非有限抛 ValueError。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("%s 必须为数值类型" % name)
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("%s 必须为有限值" % name)
    return result


def _check_white(white):
    w = _check_scalar(white, "white")
    if not (0.0 < w <= 1.0):
        raise ValueError("white 必须位于区间 (0, 1]")
    return w


def aces(x, white=1.0):
    """参数化 ACES 曲线 f(x) = r(x)/r(1) * white（不钳位）。"""
    xv = _check_scalar(x, "x")
    wv = _check_white(white)
    return _raw(xv) / _R1 * wv


def _newton(y, white):
    """解 f(x) = y。调用方负责入参校验与计数清零。

    纯牛顿迭代（配合域投影/回退保护，方向始终来自当前导数），
    无解析求根、无 LUT。每个迭代步累加一次全局计数。
    """
    global _iter_count

    # 端点：在精确根处做一个步长为 0 的牛顿步，结果逐位精确且计 1 步
    if y == 0.0:
        _iter_count += 1
        return 0.0
    if y == white:
        _iter_count += 1
        return 1.0

    # 转为解 r(x) = t；容差换算回 y 空间的 1e-12
    t = y * _R1 / white
    tol = 1e-12 * _R1 / white

    x = t  # 初始猜测
    steps = 0
    while steps < _BUDGET:
        steps += 1

        num = x * (2.51 * x + 0.03)
        den = x * (2.43 * x + 0.59) + 0.14
        rv = num / den
        res = rv - t

        if abs(res) <= tol:
            break

        d_num = 5.02 * x + 0.03
        d_den = 4.86 * x + 0.59
        deriv = (d_num * den - num * d_den) / (den * den)

        x_new = x - res / deriv

        # 保护：非有限/越负 -> 退回半步；爆发式增长 -> 限制单步增幅
        if not math.isfinite(x_new) or x_new < 0.0:
            x_new = x * 0.5 if x > 0.0 else 0.0
        else:
            cap = x * 8.0 + 1.0
            if x_new > cap:
                x_new = cap

        # 回退：保证残差绝对值下降，避免饱和段振荡
        if math.isfinite(x_new) and x_new != x:
            new_res = _raw(x_new) - t
            guard = 0
            while abs(new_res) >= abs(res) and guard < 16 and x_new > 0.0:
                x_new = 0.5 * (x + x_new)
                if x_new == x:
                    break
                new_res = _raw(x_new) - t
                guard += 1

        if x_new == x:
            # 机器精度级别停滞，根已无法再改进
            break
        x = x_new

    _iter_count += steps
    return x


def invert_aces(y, white=1.0):
    """牛顿迭代反解 f(x)=y。残差 <= 1e-12，端点精确。"""
    global _iter_count

    yv = _check_scalar(y, "y")
    wv = _check_white(white)

    # 曲线未钳位：可解范围为 [0, white * r(inf)/r(1))
    if yv < 0.0 or yv > wv * _LIMIT_COEF:
        raise ValueError("y 超出当前 white 下的可解范围")

    _iter_count = 0
    return _newton(yv, wv)


def iterations():
    """返回最近一次求解调用累计的牛顿步数。"""
    return _iter_count


def encode_rgb(rgb, white=1.0):
    """线性三分量 -> 曲线 -> 8 位码值（round-half-up，不归因白点钳位）。"""
    global _iter_count

    wv = _check_white(white)
    if not isinstance(rgb, (tuple, list)):
        raise TypeError("rgb 必须为三元序列")
    if len(rgb) != 3:
        raise ValueError("rgb 必须恰好包含三个分量")

    codes = []
    for component in rgb:
        value = _check_scalar(component, "rgb 分量")
        if value < 0.0 or value > 1.0:
            raise ValueError("rgb 分量必须位于 [0, 1]")
        # 按 f(x)/white = r(x)/r(1) 归一化量化，保证 0..255 全码可达
        normalized = _raw(value) / _R1
        code = int(normalized * 255.0 + 0.5)
        if code < 0:
            code = 0
        elif code > 255:
            code = 255
        codes.append(code)

    _iter_count = 0
    return tuple(codes)


def decode_rgb(codes, white=1.0):
    """8 位码值 -> 反量化 -> 牛顿反解 -> 线性三分量。"""
    global _iter_count

    wv = _check_white(white)
    if not isinstance(codes, (tuple, list)):
        raise TypeError("codes 必须为三元序列")
    if len(codes) != 3:
        raise ValueError("codes 必须恰好包含三个码值")

    _iter_count = 0
    values = []
    for code in codes:
        if isinstance(code, bool) or not isinstance(code, int):
            raise TypeError("码值必须为 int")
        if code < 0 or code > 255:
            raise ValueError("码值必须位于 [0, 255]")
        target = code / 255.0 * wv
        values.append(_newton(target, wv))

    return tuple(values)
