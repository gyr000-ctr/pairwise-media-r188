# q25_pyramid

## 题面（可直接粘贴）

拉普拉斯金字塔融合（差分残差 + 精确重建 + 掩膜混合）。要点：build(gray, levels) 接收行列嵌套的浮点灰度图，返回 levels+1 层金字塔，第 i 层是第 i 个高斯层与上一层最近邻上采样之差，最后一层保留最低频；reconstruct(pyr) 自顶向下累加残差还原原图；blend(a, b, mask) 按 mask 逐像素做线性插值。约束：重建结果必须与原始图像逐像素一致，误差 ≤1e-9；下采样必须用 2×2 盒均值且每层尺寸严格减半，levels 必须是正整数，尺寸不能被 2 的 levels 次幂整除或相邻层不是两倍关系都必须报错；mask 每个像素必须在 [0,1] 内，越界必须报错；边界必须逐条覆盖：levels 为 1、全 0 掩膜、全 1 掩膜、空图、非矩形图；非法层数与非法尺寸可区分报错。 工作目录为仓库内的 q25_pyramid/。 验收：cd q25_pyramid && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_pyramid && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图像处理
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
