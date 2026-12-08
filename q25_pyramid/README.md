# q25_pyramid

## 题面（可直接粘贴）

拉普拉斯金字塔融合（逐层缓存 + 逐位重建）。Pyramid(gray,levels) 构造时算好高斯缓存，laplacian() 返回 levels+1 层（第 i 层为高斯减下层上采样，末层低频），gaussian(i)/laplacian() 恒返回同一对象，reconstruct() 自顶向下累加，blend 按 mask 插值。约束：下采样 2×2 均值、上采样复制；重建逐位等于原始，各层加顶层均值等于原图均值（≤1e-12）；rebuilds() 记上次重建读的层数，一次重建恰为 levels，重复不累加；64×64、6 层重建取层 400 轮须在 400 ms 内（重算下采样必超时）；levels 非整数 TypeError、非正或不整除 2^levels ValueError；掩膜越界 ValueError、尺寸不符 IndexError、像素非数值 TypeError。 工作目录为仓库内的 q25_pyramid/；约束核对以仓库内可复跑的测试交付，验收：cd q25_pyramid && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
