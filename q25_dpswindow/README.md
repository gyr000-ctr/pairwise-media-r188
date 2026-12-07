# q25_dpswindow

## 题面（可直接粘贴）

战斗日志滑窗 DPS（fsum 逐位 + 左开右闭 + 峰值对齐）。DpsWindow(window) 追加 (t,dmg)，dps(t) 为 (t-window,t] 内伤害和÷window，peak() 为各事件时刻 dps 的最大值，reset() 清空。约束：dps 恰等于 fsum(窗口内伤害)/window，不得改写为乘法；peak 与各事件时刻 dps 的最大值逐位相等且查询无副作用；时间递增、伤害非负、同刻可累加；非数值抛 TypeError，window 非正或非有限、伤害为负或非有限抛 ValueError；时间回退抛 IndexError，reset 后可接受更早时间。 工作目录为仓库内的 q25_dpswindow/。 验收：cd q25_dpswindow && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_dpswindow && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
