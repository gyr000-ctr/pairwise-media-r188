"""Kaiser 窗 sinc 多相重采样核（仅标准库）。

核系数（归一化前）::

    k(t) = cutoff * sinc(cutoff * t)
                  * I0(beta * sqrt(1 - (t / half)^2)) / I0(beta)

其中 ``sinc(x) = sin(pi*x) / (pi*x)``（归一化 sinc，sinc(0)=1），
``half = (taps - 1) / 2``，t 取关于中心对称的整数网格。核为回文核：
负半轴系数直接由正半轴镜像复制，保证 ``kernel() == list(reversed(kernel()))``
逐位成立。

多相表 ``polyphase`` 每行对应一个相对相位 ``p / phases``，第 0 行就是
``kernel(...)`` 返回的同一归一化核。引擎固定使用 33 抽头、beta=8.6、
64 相的规范参数，分相表按参数缓存，避免逐样本重建核表。
"""

import math
from collections.abc import Sequence

#: 重采样引擎的规范约束参数
DEFAULT_TAPS = 33
DEFAULT_BETA = 8.6
DEFAULT_PHASES = 64

#: 分相核表缓存：(cutoff, taps, beta, phases) -> 行表
_TABLE_CACHE = {}

#: 上一次单样本取数实际读到的相下标（恒为长度 1 的元组）
_last_phases = ()


def _i0(x):
    """第一类零阶修正贝塞尔函数 I0(x)，幂级数求和（仅标准库）。"""
    ax = abs(x)
    if ax == 0.0:
        return 1.0
    # I0(x) = sum_{m=0}^inf (x^2/4)^m / (m!)^2
    y = ax * ax * 0.25
    term = 1.0
    total = 1.0
    m = 1
    while m < 1000:
        term *= y / (m * m)
        total += term
        if term <= 1e-18 * total:
            break
        m += 1
    return total


def _sinc_normalized(x):
    """归一化 sinc：sin(pi*x)/(pi*x)，sinc(0)=1。"""
    if x == 0.0:
        return 1.0
    return math.sin(math.pi * x) / (math.pi * x)


def _as_real(name, value):
    """把参数校验为有限实数 float；类型错 TypeError，取值错 ValueError。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _check_taps(taps):
    # 显式拒绝 bool（bool 虽是 int 子类，但 True 不是合法抽头数）
    if isinstance(taps, bool) or not isinstance(taps, int):
        raise TypeError("taps must be an integer")
    if taps < 1 or taps % 2 == 0:
        # 回文核需要正奇数抽头，中心才有唯一的零偏移抽头
        raise ValueError("taps must be a positive odd integer")
    return taps


def _check_cutoff(cutoff):
    c = _as_real("cutoff", cutoff)
    if not (0.0 < c <= 1.0):
        raise ValueError("cutoff must be in (0.0, 1.0]")
    return c


def _check_beta(beta):
    b = _as_real("beta", beta)
    if b < 0.0:
        raise ValueError("beta must be >= 0")
    return b


def _check_phases(phases):
    if isinstance(phases, bool) or not isinstance(phases, int):
        raise TypeError("phases must be a positive integer")
    if phases <= 0:
        raise ValueError("phases must be positive")
    return phases


def _windowed_coef(cutoff, t, beta, half, i0_beta):
    """计算公式在坐标 t 处的一个未归一化抽头值。"""
    sinc_value = _sinc_normalized(cutoff * t)
    if half == 0.0:
        # 单抽头即中心抽头，Kaiser 窗在中心的归一化值恒为 1
        window = 1.0
    else:
        radicand = 1.0 - (t / half) ** 2
        if radicand < 0.0:
            # 分相平移后端点可能略微超出支撑域，Kaiser 窗在域外按 0 钳制
            radicand = 0.0
        window = _i0(beta * math.sqrt(radicand)) / i0_beta
    return cutoff * sinc_value * window


def _normalize(raw):
    """按 fsum 求归一化分母后逐点相除。"""
    total = math.fsum(raw)
    return [value / total for value in raw]


def kernel(cutoff, taps, beta):
    """归一化 Kaiser 窗 sinc 系数表（回文，返回长度 taps 的 list[float]）。"""
    taps = _check_taps(taps)
    cutoff = _check_cutoff(cutoff)
    beta = _check_beta(beta)

    center = taps // 2
    half = float(center)
    i0_beta = _i0(beta)

    def coefficient(k):
        return _windowed_coef(cutoff, float(k), beta, half, i0_beta)

    # 只计算非负偏移，负半轴原样镜像，保证回文逐位相等
    raw = [coefficient(k) for k in range(center, 0, -1)]
    raw.append(coefficient(0))
    raw.extend(coefficient(k) for k in range(1, center + 1))
    return _normalize(raw)


def polyphase(cutoff, taps, beta, phases):
    """分相核表：phases 行、每行 taps 个系数；第 0 行与 kernel 逐位相等。"""
    taps = _check_taps(taps)
    cutoff = _check_cutoff(cutoff)
    beta = _check_beta(beta)
    phase_count = _check_phases(phases)

    # 第 0 行直接取 kernel 的结果，确保逐位一致
    rows = [kernel(cutoff, taps, beta)]

    center = taps // 2
    half = float(center)
    i0_beta = _i0(beta)

    for phase in range(1, phase_count):
        shift = phase / phase_count
        raw = []
        for i in range(taps):
            # 第 i 个抽头对齐输入网格 m-center+i，对应核坐标
            # (i-center) - shift，即输出位置 m + shift 处的插值核
            t_coord = (i - center) - shift
            raw.append(_windowed_coef(cutoff, t_coord, beta, half, i0_beta))
        rows.append(_normalize(raw))
    return rows


def phase_of(pos, phases):
    """位置 pos 所属的相对相位下标：只看小数部分（Python 非负取模语义）。"""
    phase_count = _check_phases(phases)
    pos = _as_real("pos", pos)
    fraction = pos % 1.0
    phase = int(fraction * phase_count)  # fraction >= 0，截断即取整
    if phase >= phase_count:
        phase = phase_count - 1
    elif phase < 0:
        phase = 0
    return phase


def _check_samples(samples):
    """校验样本序列：非序列 TypeError；含非有限/非数值元素 ValueError。"""
    if isinstance(samples, (str, bytes, bytearray, memoryview)) or not isinstance(
        samples, Sequence
    ):
        raise TypeError("samples must be a sequence of real numbers")
    for value in samples:
        if isinstance(value, bool):
            continue
        if not isinstance(value, (int, float)):
            raise ValueError("sample values must be real numbers")
        if not math.isfinite(value):
            raise ValueError("sample values must be finite")
    return samples


def _check_ratio(ratio):
    """校验重采样比例：有限正数；类型错 TypeError，取值错 ValueError。"""
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio must be a positive real number")
    result = float(ratio)
    if not math.isfinite(result) or result <= 0.0:
        raise ValueError("ratio must be a finite positive number")
    return result


def _output_length(sample_count, ratio):
    """输出长度 floor(n * ratio + 0.5)（四舍五入的题面定义）。"""
    return math.floor(sample_count * ratio + 0.5)


def _cutoff_for_ratio(ratio):
    """比例到核截止频率的映射：升采样满带 cutoff=1，降采样按比例收缩。"""
    return min(ratio, 1.0)


def _table_for(cutoff, taps, beta, phases):
    """取（或构建并缓存）分相核表。"""
    key = (cutoff, taps, beta, phases)
    table = _TABLE_CACHE.get(key)
    if table is None:
        table = polyphase(cutoff, taps, beta, phases)
        _TABLE_CACHE[key] = table
    return table


def _sample_one(samples, ratio, index, table, phase_count):
    """计算单个输出样本：只读取 phase_of 选定的那一行，并逐点归一。

    分子与分母沿同一组抽头、同一顺序做配对累加：常数输入 c 时
    分子就是分母逐项乘以 c（c=1 时乘法恒等，c=0.25 等 2 的幂时
    缩放严格无舍入），故 ``num / den`` 对常数输入逐位保真。
    超出样本范围的抽头按零填充，且其系数不参与该点的归一化和。
    """
    global _last_phases

    pos = index / ratio
    phase = phase_of(pos, phase_count)
    _last_phases = (phase,)

    row = table[phase]
    center = len(row) // 2
    integer_pos = int(pos)  # pos >= 0（index >= 0, ratio > 0）
    base = integer_pos - center
    sample_count = len(samples)

    numerator = 0.0
    denominator = 0.0
    for i, coefficient in enumerate(row):
        sample_index = base + i
        if 0 <= sample_index < sample_count:
            value = samples[sample_index]
            numerator += coefficient * value
            denominator += coefficient
    return numerator / denominator


def sample_at(samples, ratio, index):
    """只读该位置所属的一个相，输出单个重采样样本。"""
    samples = _check_samples(samples)
    ratio = _check_ratio(ratio)
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index must be an integer")

    length = _output_length(len(samples), ratio)
    if index < 0 or index >= length:
        raise IndexError("sample index out of range")

    # ratio == 1：恒等，原样返回对应样本
    if ratio == 1.0:
        return samples[index]

    table = _table_for(
        _cutoff_for_ratio(ratio), DEFAULT_TAPS, DEFAULT_BETA, DEFAULT_PHASES
    )
    return _sample_one(samples, ratio, index, table, DEFAULT_PHASES)


def phases_touched():
    """上一次单样本取数读了几个相（本实现每次只取一行，恒为 1）。"""
    return len(_last_phases)


def resample(samples, ratio):
    """按分相表做有理（比例）重采样，返回长度 floor(n*ratio+0.5) 的列表。"""
    samples = _check_samples(samples)
    ratio = _check_ratio(ratio)

    length = _output_length(len(samples), ratio)

    # ratio == 1：原样返回（校验已完成，含 NaN/类型检查）
    if ratio == 1.0:
        return samples

    table = _table_for(
        _cutoff_for_ratio(ratio), DEFAULT_TAPS, DEFAULT_BETA, DEFAULT_PHASES
    )

    output = [0.0] * length
    for index in range(length):
        output[index] = _sample_one(samples, ratio, index, table, DEFAULT_PHASES)
    return output


def gain_at(ratio):
    """该比例下的直流增益：对应截止频率归一化核的 fsum。"""
    ratio = _check_ratio(ratio)
    cutoff = _cutoff_for_ratio(ratio)
    return math.fsum(kernel(cutoff, DEFAULT_TAPS, DEFAULT_BETA))
