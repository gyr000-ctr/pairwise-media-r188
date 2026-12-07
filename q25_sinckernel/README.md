# q25_sinckernel

## 题面（可直接粘贴）

Kaiser 窗 sinc 重采样核（归一化 + 取样 + 增益）。抽头取 cutoff·sinc(cutoff·t)·w(t)，t 为相对核中心的偏移，sinc(x)=sin(pi·x)/(pi·x)，w(t) 为对称 Kaiser 窗 I0(beta·sqrt(1-(t/half)^2))/I0(beta)，系数表除以总和。输出长度按 floor(n·ratio+0.5) 取整，每个输出点在分数位置取样并逐点重新归一化权重，越界下标钳到 [0,n-1]。约束：系数表长度等于 taps 且关于中心逐位对称，与解析式误差 ≤1e-9；常数输入必须原样输出（≤1e-9），ratio 为 1 时逐样本恒等（≤1e-9）；gain_at 在合法比例上恒为 1±1e-9；边界必须逐条覆盖：taps 为 1、空样本、ratio 恰为 1、冲激峰值、beta 为 0；非法抽头数与非法比例可区分报错。 工作目录为仓库内的 q25_sinckernel/。 验收：cd q25_sinckernel && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_sinckernel && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
