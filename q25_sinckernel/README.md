# q25_sinckernel

## 题面（可直接粘贴）

Kaiser 窗 sinc 重采样（回文核 + 增益 + 保真）。抽头 cutoff·sinc(cutoff·t)·I0(beta·√(1-(t/half)²))/I0(beta)，归一；resample 长度为 floor(n·ratio+0.5)、分数取样、逐点归一。约束：33 抽头、beta 8.6、逐位回文；gain_at(r)=fsum(kernel(min(1,r),33,8.6))；常数输出恰 1.0，ratio 为 1 原样返回；taps 非整数 TypeError、取值错 ValueError、samples 非序列 TypeError；比例或样本非法 ValueError。 工作目录为仓库内的 q25_sinckernel/。 验收：cd q25_sinckernel && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
