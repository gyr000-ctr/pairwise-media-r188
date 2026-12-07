"""拉普拉斯金字塔缓存重建与融合（初始未实现，仅标准库）。"""


class Pyramid:
    """拉普拉斯金字塔缓存重建与融合"""

    def __init__(self, gray, levels):
        """构造：一次算好逐层下采样缓存"""
        raise NotImplementedError

    def laplacian(self):
        """返回 levels+1 层拉普拉斯金字塔"""
        raise NotImplementedError

    def gaussian(self, level):
        """只读第 level 层高斯缓存"""
        raise NotImplementedError

    def rebuilds(self):
        """上一次重建读了几层缓存"""
        raise NotImplementedError

    def reconstruct(self):
        """自顶向下只读缓存重建"""
        raise NotImplementedError


def build(gray, levels):
    """构造带缓存的 Pyramid"""
    raise NotImplementedError


def blend(a, b, mask):
    """按掩膜逐像素融合"""
    raise NotImplementedError
