# q25_tonemap

## 题面（可直接粘贴）

色调映射与反解（逐位解析式 + 端点闭合 + 严格单调）。Reinhard 取 x/(1+x)，ACES 取 (x·(2.51·x+0.03))/(x·(2.43·x+0.59)+0.14) 后钳到 [0,1]；反解取 y/(1-y)，clip01 把实数钳到 [0,1]。约束：正解必须与上述解析式逐位相等，不得改写运算顺序；反解在 y=1-2^-52 处与正解逐位闭合，且反解不得溢出；Reinhard 严格递增、严格小于 1，ACES 严格递增并只在端点钳位；非数值抛 TypeError，负值与一切非有限值抛 ValueError；反解定义域是 [0,1)，y≥1 一律抛 ValueError。 工作目录为仓库内的 q25_tonemap/。 验收：cd q25_tonemap && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_tonemap && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
