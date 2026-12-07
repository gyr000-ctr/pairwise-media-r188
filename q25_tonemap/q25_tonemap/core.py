"""参数化 ACES 曲线族与牛顿反解（初始未实现，仅标准库）。"""


def aces(x, white=1.0):
    """参数化 ACES 曲线族"""
    raise NotImplementedError


def invert_aces(y, white=1.0):
    """牛顿迭代反解"""
    raise NotImplementedError


def iterations():
    """最近一次求解的迭代步数"""
    raise NotImplementedError
