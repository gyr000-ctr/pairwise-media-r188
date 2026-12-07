"""手柄摇杆响应曲线（初始未实现，仅标准库）。"""


def apply(x, y, deadzone, curve):
    """死区与曲线映射"""
    raise NotImplementedError


def magnitude(x, y):
    """摇杆幅值"""
    raise NotImplementedError


def invert(x, y, deadzone, curve):
    """输出反解回输入"""
    raise NotImplementedError
