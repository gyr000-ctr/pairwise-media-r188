# q25_stickcurve

## 题面（可直接粘贴）

摇杆死区迟滞映射（死区 + 迟滞 + 量化）。约束：apply(x, y, cfg) 按 scale_x/scale_y 缩放，radial 用 hypot、axis 用 max(|x|,|y|)（mode 缺省 radial）；m>deadzone+hysteresis 激活、≤deadzone 归零；激活时 u=(m−deadzone)/(1−deadzone) 钳到 [0,1] 查 slope_table(curve)[k]，方向保持、幅值取格值，否则原点；状态存 cfg（同 cfg 共享、异 cfg 隔离），toggles() 累计零↔非零跃迁；表 256 项 (k/255)^curve、首末 0/1，按 curve 缓存，precomputes() 换参加一；h>0 边缘抖动不加 toggles；越界钳到单位圆、幅值单调不减；5 万次同参 apply≤400ms；类型错 TypeError、值错 ValueError。 工作目录为仓库内的 q25_stickcurve/；约束核对以仓库内可复跑的测试交付，验收：cd q25_stickcurve && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_stickcurve && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：其他
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
