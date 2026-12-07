"""Kaiser 窗 sinc 重采样核（初始未实现，仅标准库）。"""


def kernel(cutoff, taps, beta):
    """归一化 Kaiser 窗 sinc 系数表"""
    raise NotImplementedError


def resample(samples, ratio):
    """按核做有理重采样"""
    raise NotImplementedError


def gain_at(ratio):
    """该比例下的直流增益"""
    raise NotImplementedError
