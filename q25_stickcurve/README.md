# q25_stickcurve

## 题面（可直接粘贴）

手柄摇杆响应曲线（死区重映射 + 幂曲线 + 可逆反解）。要点：先算输入幅值 m=hypot(x,y)，m≤deadzone 时输出原点，否则把 m 线性重映射到 (0,1] 再取 curve 次幂得到输出幅值，输出方向必须与输入方向一致；invert 用 1/curve 次幂反推幅值，再按同一方向映射回输入幅值。约束：幅值超过 1 的部分必须钳到单位圆上且方向不变，同一方向下输出幅值必须随输入幅值单调不减；invert 与 apply 必须互逆，往返误差 ≤1e-9；deadzone 必须在 [0,1)、curve 必须是正的有限数，否则每一次调用都必须报错；边界必须逐条覆盖：幅值恰等于死区、幅值为 0、幅值恰为 1、curve 小于 1、超范围输入；非法 deadzone 与非法 curve 可区分报错。 工作目录为仓库内的 q25_stickcurve/。 验收：cd q25_stickcurve && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_stickcurve && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：其他
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
