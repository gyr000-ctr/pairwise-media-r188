"""参数化 ACES 曲线族与 8 位闭环（初始未实现，仅标准库）。"""


def aces(x, white=1.0):
    """参数化 ACES 曲线族"""
    raise NotImplementedError


def invert_aces(y, white=1.0):
    """牛顿迭代反解"""
    raise NotImplementedError


def iterations():
    """最近一次求解的累计步数"""
    raise NotImplementedError


def encode_rgb(rgb, white=1.0):
    """线性三分量到 8 位码值"""
    raise NotImplementedError


def decode_rgb(codes, white=1.0):
    """8 位码值到线性三分量"""
    raise NotImplementedError
