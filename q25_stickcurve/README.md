# q25_stickcurve

## 题面（可直接粘贴）

手柄摇杆响应曲线（死区 + 幂曲线 + 反解守护）。m=hypot(x,y)，m≤deadzone 输出原点，否则线性重映射到 (0,1] 再取 curve 次幂，方向不变；invert 取 1/curve 次幂反推再映射回输入幅值。约束：curve 为 1 时 apply 逐位等于 (m-deadzone)/(1-deadzone)；invert 零点归零，互逆只在死区外成立（≤1e-9）；同向输出幅值随输入单调不减，超范围输入钳到单位圆；invert 幅值不得溢出 [deadzone,1]；非数值 TypeError，deadzone 出界或 curve 非正非有限 ValueError。 工作目录为仓库内的 q25_stickcurve/。 验收：cd q25_stickcurve && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
