# q25_dpswindow

## 题面（可直接粘贴）

战斗日志滑窗 DPS（事件队列 + 滚动累加 + 摊销查询）。DpsWindow(window) 追加 (t,dmg)，dps(t) 为 (t-window,t] 内伤害和÷window，peak() 为各事件时刻 dps 最大值，reset() 清空，rescans() 累计整表重扫次数。约束：查询只许前进队首队尾指针并增减滚动和，不得逐次重扫；1000 次非递减查询后 rescans() 仍为 0；结果与 fsum(窗口内伤害)/window 相对误差 ≤1e-12；事件与查询共用一个非递减水位，回退的事件时间抛 IndexError，回退的查询允许重扫一次并计一次数；非数值抛 TypeError，window 非正或非有限、伤害为负或非有限抛 ValueError；4 万次追加加 4 万次查询须在 400 ms 内（逐查询重扫必然超时）。 工作目录为仓库内的 q25_dpswindow/；约束核对以仓库内可复跑的测试交付，验收：cd q25_dpswindow && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
