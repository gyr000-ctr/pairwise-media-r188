# q25_stickcurve

## 题面（可直接粘贴）

手柄摇杆响应曲线（斜率表 + 256 格量化 + 反解守护）。m=hypot(x,y)，m≤deadzone 输出原点，否则 u=m·slope+offset（slope=1/(1-d)、offset=-d/(1-d)）钳到 [0,1] 取最近格点 k，输出 slope_table(d,curve)[k]，方向不变；invert 用缓存的 1/curve 反推幅值。约束：slope_table(d,c) 是 256 项 (k/255)^c，首格 0、末格 1；同一 (deadzone,curve) 只预计算一次，precomputes() 记建表次数，重复调用不再增加、换参加一；量化后互逆误差 ≤5e-3，超范围钳到单位圆；5 万次同参 apply 须在 400 ms 内（每次重建表必然超时）；非数值 TypeError，deadzone 出界或 curve 非法 ValueError。 工作目录为仓库内的 q25_stickcurve/。 验收：cd q25_stickcurve && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
