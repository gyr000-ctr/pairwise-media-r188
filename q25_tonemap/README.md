# q25_tonemap

## 题面（可直接粘贴）

参数化 ACES 曲线族与牛顿反解（曲线族 + 8 位闭环 + 迭代预算）。约束：aces(x, white=1.0) 为 ACES 有理式除以其 1 处值再乘白点，不钳位、严格单调、f(0)=0、f(1)=white，white∈(0,1]；invert_aces(y, white) 只许牛顿迭代解 f(x)=y，不得解析求根或建 LUT，残差 ≤1e-12，端点精确，超范围/负值/非有限抛 ValueError，非数值抛 TypeError，白点越界抛 ValueError；encode_rgb 走 线性→曲线→量化到 8 位，decode_rgb 走 反量化→反解→线性，任何 0..1 分量往返误差 ≤2/255，相邻码反解值严格递增且每码可达（不得有死区）；iterations() 为最近一次调用的累计步数，整链等于逐通道之和且 ≤64，每次更新；边界：码 0/255、纯黑纯白、单通道越界；两万次反解 <400ms。 工作目录为仓库内的 q25_tonemap/；约束核对以仓库内可复跑的测试交付，验收：cd q25_tonemap && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
