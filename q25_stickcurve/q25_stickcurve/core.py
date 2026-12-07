"""摇杆双死区迟滞映射（初始未实现，仅标准库）。"""


def apply(x, y, cfg):
    """双死区迟滞映射"""
    raise NotImplementedError


def slope_table(curve):
    """256 格幂曲线量化表"""
    raise NotImplementedError


def precomputes():
    """累计建表次数"""
    raise NotImplementedError


def toggles():
    """累计零↔非零跃迁次数"""
    raise NotImplementedError
