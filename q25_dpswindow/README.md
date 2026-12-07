# q25_dpswindow

## 题面（可直接粘贴）

战斗日志滑窗 DPS 统计（时间单调 + 左开右闭窗口 + 峰值）。要点：DpsWindow(window) 按时间追加 (t, dmg) 事件，dps(t) 返回区间 (t-window, t] 内伤害之和除以 window，peak() 返回全部已记录时刻里 dps 的最大值，reset() 清空历史。约束：追加的时间必须单调不减，回退必须报错；伤害必须非负，同一时刻允许多次追加并累加；window 必须是正的有限数且查询必须没有副作用，任意非负时刻的查询结果都必须可重现且与逐条求和一致（误差 ≤1e-9）；边界必须逐条覆盖：空历史、t 恰好等于窗口左端、窗口完全滑出、单点与多点、reset 后重新使用；非法 window 与非法伤害可区分报错。 工作目录为仓库内的 q25_dpswindow/。 验收：cd q25_dpswindow && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
