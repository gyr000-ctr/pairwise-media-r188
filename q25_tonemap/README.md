# q25_tonemap

## 题面（可直接粘贴）

分段 LUT 色调映射与二分反查。Reinhard 取 x/(1+x)，ACES 取 (x·(2.51·x+0.03))/(x·(2.43·x+0.59)+0.14) 后钳到 [0,1]；build_lut 在 [0,64] 上等距取点，存 (映射值, 输入) 对；invert_reinhard 只许在 LUT 的映射值列上二分，再在命中分段内线性插值。约束：正解必须与上述解析式逐位相等，不得改写运算顺序；映射值严格递增；反查与解析反解 y/(1-y) 误差 ≤2e-3，端点 y=0 与 LUT 末端取到精确值；probes() 记本次二分的比较次数，不超过 log2(LUT 长度)+1；3 万次反查须在 400 ms 内（逐次线性扫描必然超时）；非数值抛 TypeError，负值、非有限值、超出 LUT 覆盖的 y 抛 ValueError。 工作目录为仓库内的 q25_tonemap/。 验收：cd q25_tonemap && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
