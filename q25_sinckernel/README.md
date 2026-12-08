# q25_sinckernel

## 题面（可直接粘贴）

Kaiser 窗 sinc 多相重采样（回文核 + 分相索引 + 逐位保真）。抽头 cutoff·sinc(cutoff·t)·I0(beta·√(1-(t/half)²))/I0(beta) 归一后按行存表，第 0 行与 kernel 逐位相等；phase_of 只看小数部分，sample_at 输出单样本只许读该相，resample 长度 floor(n·ratio+0.5)、逐点归一、ratio 为 1 原样返回。约束：33 抽头、beta 8.6、64 相；phases_touched() 记录单样本读了几相，恒为 1；常数输入逐位保真；3 万输出样本须在 400 ms 内（逐样本重建核表必然超时）；taps 非整数 TypeError、取值错 ValueError、samples 非序列 TypeError；比例或样本非法 ValueError。 工作目录为仓库内的 q25_sinckernel/；约束核对以仓库内可复跑的测试交付，验收：cd q25_sinckernel && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
