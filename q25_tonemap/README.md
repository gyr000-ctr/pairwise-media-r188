# q25_tonemap

## 题面（可直接粘贴）

参数化 ACES 曲线族与牛顿反解（曲线族端点 + 牛顿迭代 + 收敛判据）。约束：aces(x, white=1.0) 取 ACES 有理式除以其在 1 处的值再乘白点，不钳位、严格单调、f(0)=0 且 f(1)=white，white∈(0,1] 缺省 1；invert_aces(y, white=1.0) 必须牛顿迭代解 f(x)=y，不得解析求根或建 LUT，至多 64 步、输出残差 ≤1e-12，y=0 与 y=white 精确返回 0 与 1；iterations() 返回最近一次求解步数，每次更新且 1≤步数≤64；正解逐位等于有理式除以其 1 处值再乘 white，不得改运算顺序；y 逼近 1 且白点使 1 接近渐近值时须稳定收敛不溢出；y 超可解范围、负值或非有限值抛 ValueError，非数值抛 TypeError，白点越界抛 ValueError；两万次反解须在 400 ms 内。 工作目录为仓库内的 q25_tonemap/。 验收：cd q25_tonemap && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
