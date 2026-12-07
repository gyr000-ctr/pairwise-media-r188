"""分段 LUT 色调映射与二分反查（初始未实现，仅标准库）。"""


def reinhard(x):
    """Reinhard 曲线"""
    raise NotImplementedError


def aces(x):
    """ACES 近似曲线"""
    raise NotImplementedError


def build_lut(segments):
    """等距分段 LUT"""
    raise NotImplementedError


def invert_reinhard(y, lut):
    """在 LUT 上二分反查"""
    raise NotImplementedError


def probes():
    """上一次二分的比较次数"""
    raise NotImplementedError


def clip01(v):
    """钳到 [0, 1]"""
    raise NotImplementedError
