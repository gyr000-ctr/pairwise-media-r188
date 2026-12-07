"""Kaiser 窗 sinc 多相重采样核（初始未实现，仅标准库）。"""


def kernel(cutoff, taps, beta):
    """归一化 Kaiser 窗 sinc 系数表"""
    raise NotImplementedError


def polyphase(cutoff, taps, beta, phases):
    """分相核表，每行一个相对相位"""
    raise NotImplementedError


def phase_of(pos, phases):
    """位置所属的相对相位下标"""
    raise NotImplementedError


def sample_at(samples, ratio, index):
    """只读该相输出单个样本"""
    raise NotImplementedError


def phases_touched():
    """上一次单样本取数读了几相"""
    raise NotImplementedError


def resample(samples, ratio):
    """按分相表做有理重采样"""
    raise NotImplementedError


def gain_at(ratio):
    """该比例下的直流增益"""
    raise NotImplementedError
