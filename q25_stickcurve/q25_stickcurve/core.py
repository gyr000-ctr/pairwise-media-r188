"""摇杆死区迟滞映射（死区 + 迟滞 + 量化），仅使用 Python 标准库。

对外接口：

- ``apply(x, y, cfg)``：按 ``scale_x/scale_y`` 缩放输入，按 ``mode`` 选取
  幅值度量（``radial`` 用 ``hypot``，``axis`` 用 ``max(|x|, |y|)``，缺省
  radial），经死区 + 迟滞状态机判定激活，激活后把
  ``u=(m-deadzone)/(1-deadzone)`` 钳到 [0,1]，量化到 256 格幂曲线表，
  输出保持输入方向、幅值取格值；未激活输出原点。
- ``slope_table(curve)``：返回 256 项 ``(k/255)**curve`` 量化表，按 curve
  缓存；每次缓存未命中真正建表时 ``precomputes()`` 加一。
- ``precomputes()``：累计建表次数。
- ``toggles()``：累计各 cfg 上输出零 ↔ 非零的跃迁次数。

运行态保存在每个 cfg 字典自身的私有键中：同一个 cfg 对象共享状态，
不同 cfg 对象（即使内容相同）彼此隔离。
"""

import math

#: 256 格幂曲线量化表缓存：curve -> list[float]，表项 t[k] = (k/255)^curve。
_TABLE_CACHE = {}

#: 累计实际建表（缓存未命中）次数。
_precomputes = 0

#: 累计零 ↔ 非零输出跃迁次数（跨所有 cfg）。
_toggles = 0

#: 存放在 cfg 字典内的运行态键名，避免与用户配置字段冲突。
_STATE_KEY = "__q25_stickcurve_state__"


def slope_table(curve):
    """返回 256 格幂曲线量化表。

    表长 256，``t[0] == 0.0``、``t[255] == 1.0``，
    ``t[k] = (k / 255.0) ** curve`` 且对 ``curve > 0`` 严格递增。
    结果按 ``curve`` 缓存，同一 curve 只建一次表。
    """
    global _precomputes

    table = _TABLE_CACHE.get(curve)
    if table is None:
        table = [(k / 255.0) ** curve for k in range(256)]
        _TABLE_CACHE[curve] = table
        _precomputes += 1
    return table


def precomputes():
    """返回累计建表次数（每换一个未缓存的 curve 加一）。"""
    return _precomputes


def toggles():
    """返回累计的零 ↔ 非零输出跃迁次数。"""
    return _toggles


def _is_number(value):
    """配置/输入数值判定：接受 int 与 float（bool 是 int 子类，一并接受）。"""
    return isinstance(value, (int, float))


def _validate_xy(x, y):
    if not _is_number(x):
        raise TypeError("x 必须是 int 或 float")
    if not _is_number(y):
        raise TypeError("y 必须是 int 或 float")
    if not math.isfinite(x) or not math.isfinite(y):
        raise ValueError("x 与 y 必须是有限数值")


def _read_number(cfg, key, default):
    """读取 cfg 中的数值字段并做类型/有限性校验，返回 float。"""
    if key not in cfg:
        return default
    value = cfg[key]
    if not _is_number(value):
        raise TypeError("cfg[%r] 必须是 int 或 float" % key)
    if not math.isfinite(value):
        raise ValueError("cfg[%r] 必须是有限数值" % key)
    return float(value)


def _resolve_cfg(cfg):
    """校验并解析 cfg，返回 (deadzone, hysteresis, curve, scale_x, scale_y, mode)。"""
    if not isinstance(cfg, dict):
        raise TypeError("cfg 必须是 dict")

    deadzone = _read_number(cfg, "deadzone", 0.0)
    if not 0.0 <= deadzone < 1.0:
        raise ValueError("deadzone 必须满足 0 <= deadzone < 1")

    hysteresis = _read_number(cfg, "hysteresis", 0.0)
    if hysteresis < 0.0:
        raise ValueError("hysteresis 必须 >= 0")

    curve = _read_number(cfg, "curve", 1.0)
    if curve <= 0.0:
        raise ValueError("curve 必须 > 0")

    scale_x = _read_number(cfg, "scale_x", 1.0)
    scale_y = _read_number(cfg, "scale_y", 1.0)
    if scale_x <= 0.0 or scale_y <= 0.0:
        raise ValueError("scale_x 与 scale_y 必须 > 0")

    mode = cfg.get("mode", "radial")
    if not isinstance(mode, str):
        raise TypeError("mode 必须是字符串")
    if mode not in ("radial", "axis"):
        raise ValueError("mode 只能是 'radial' 或 'axis'")

    return deadzone, hysteresis, curve, scale_x, scale_y, mode


def apply(x, y, cfg):
    """对摇杆输入 ``(x, y)`` 做死区 + 迟滞 + 幂曲线量化映射，返回 ``(ox, oy)``。"""
    global _toggles

    _validate_xy(x, y)
    deadzone, hysteresis, curve, scale_x, scale_y, mode = _resolve_cfg(cfg)

    # 状态挂在 cfg 自身：同一 cfg 对象共享，不同 cfg 对象隔离。
    state = cfg.get(_STATE_KEY)
    if state is None:
        state = {"active": False, "last_zero": True}
        cfg[_STATE_KEY] = state

    # 先按各轴缩放，再选取幅值度量。
    sx = x * scale_x
    sy = y * scale_y

    if mode == "axis":
        magnitude = max(abs(sx), abs(sy))
    else:
        magnitude = math.hypot(sx, sy)

    # 双阈值迟滞状态机：
    #   m <= deadzone            -> 归零并解除激活；
    #   m >  deadzone+hysteresis -> 激活；
    #   落在迟滞带内             -> 保持上一次的激活状态
    # （hysteresis == 0 时迟滞带退化为边界，边缘抖动会正常翻转计数）。
    if magnitude <= deadzone:
        active = False
    elif magnitude > deadzone + hysteresis:
        active = True
    else:
        active = state["active"]
    state["active"] = active

    if not active:
        ox = 0.0
        oy = 0.0
    else:
        # 死区重映射到 [0, 1]，并钳制越界输入（越界即满幅方向输出）。
        u = (magnitude - deadzone) / (1.0 - deadzone)
        if u <= 0.0:
            u = 0.0
        elif u >= 1.0:
            u = 1.0

        # 量化到 256 个格点 k = 0..255（最近格点，半数向上）。
        k = int(u * 255.0 + 0.5)
        if k > 255:
            k = 255
        # u >= 0 时 u*255+0.5 >= 0.5，截断取整不会得到负下标。
        gain = slope_table(curve)[k]

        # 方向保持缩放后向量的几何方向（单位向量），幅值取格值 gain；
        # gain ∈ [0, 1]，故输出必然落在单位圆内。
        radius = math.hypot(sx, sy)
        direction_x = sx / radius
        direction_y = sy / radius
        ox = gain * direction_x
        oy = gain * direction_y

    # 按实际输出的零/非零状态统计跃迁；迟滞带内的边缘抖动不会产生跃迁。
    is_zero = ox == 0.0 and oy == 0.0
    if is_zero != state["last_zero"]:
        _toggles += 1
        state["last_zero"] = is_zero

    return ox, oy
