# q25_pyramid

## 题面（可直接粘贴）

拉普拉斯金字塔（逐位重建 + DC 守恒 + 掩膜）。build(gray,levels) 返回 levels+1 层，第 i 层是高斯层减下层最近邻上采样，末层最低频；reconstruct(pyr) 自顶向下累加；blend 按 mask 线性插值。约束：下采样 2×2 均值、上采样最近邻复制；重建与原始逐位相等，各层均值加顶层均值等于原图均值（≤1e-12）；常数图残差恰 0.0、顶层等于该常数；levels 非整数 TypeError、非正或不整除 2^levels ValueError；掩膜越界 ValueError、尺寸不一致或相邻层非两倍 IndexError、像素非数值 TypeError。 工作目录为仓库内的 q25_pyramid/。 验收：cd q25_pyramid && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
