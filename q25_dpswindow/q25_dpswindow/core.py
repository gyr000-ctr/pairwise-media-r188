"""战斗日志滑窗 DPS 统计（初始未实现，仅标准库）。"""


class DpsWindow:
    """战斗日志滑窗 DPS 统计"""

    def __init__(self, window):
        """构造：窗口长度"""
        raise NotImplementedError

    def add(self, t, dmg):
        """追加一条伤害事件"""
        raise NotImplementedError

    def dps(self, t):
        """时刻 t 的滑窗 DPS"""
        raise NotImplementedError

    def peak(self):
        """历史峰值 DPS"""
        raise NotImplementedError

    def rescans(self):
        """累计整表重扫次数"""
        raise NotImplementedError

    def reset(self):
        """清空历史"""
        raise NotImplementedError
