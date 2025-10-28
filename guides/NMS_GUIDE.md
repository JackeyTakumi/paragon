# NMS参数调优指南 🎯

## 什么是NMS？

NMS（Non-Maximum Suppression）是目标检测中的后处理步骤，用于去除重复的检测框。

### 工作原理

1. **检测阶段**：YOLO检测出多个候选框
2. **NMS阶段**：根据IoU阈值去除重叠的框
3. **输出阶段**：保留最佳的检测框

```
原始检测 → NMS处理 → 最终输出
[框1,框2,框3] → [框1,框3] → [框1,框3]
```

## IoU阈值说明

IoU（Intersection over Union）衡量两个框的重叠程度：

```
IoU = 重叠面积 / 并集面积
```

- **IoU = 0**：完全不重叠
- **IoU = 1**：完全重叠
- **IoU > 阈值**：认为是重复框，删除置信度低的

## 参数调优策略

### 1. 密集人群场景

**问题**：多人重叠，容易产生重复检测框

```bash
# 严格去重，保留更多框
uv run python3 person_tracking.py --iou 0.3 --conf 0.4
```

**效果**：
- ✅ 减少重复框
- ✅ 保留重叠人物的检测
- ⚠️ 可能保留一些相近的框

### 2. 稀疏场景

**问题**：人物距离远，NMS可能误删有效框

```bash
# 宽松去重，避免漏检
uv run python3 person_tracking.py --iou 0.7 --conf 0.3
```

**效果**：
- ✅ 避免漏检
- ✅ 保留更多有效框
- ⚠️ 可能保留一些重复框

### 3. 一般场景（推荐）

**平衡设置**：

```bash
# 默认设置，适合大多数场景
uv run python3 person_tracking.py --iou 0.5 --conf 0.3
```

## 常见问题诊断

### 问题1：重复检测框过多

**症状**：
```
帧 1: 检测到 4 个目标
  目标 1: 置信度=0.856, 位置=(100,150,200,300), ID=1
  目标 2: 置信度=0.823, 位置=(105,155,205,305), ID=2  # 重叠！
  目标 3: 置信度=0.742, 位置=(300,200,400,350), ID=3
  目标 4: 置信度=0.698, 位置=(305,205,405,355), ID=4  # 重叠！
```

**解决方案**：
```bash
# 降低IoU阈值，更严格去重
uv run python3 person_tracking.py --iou 0.3
```

### 问题2：检测框丢失

**症状**：
```
帧 1: 检测到 2 个目标
帧 2: 检测到 1 个目标  # 少了一个！
帧 3: 检测到 2 个目标
```

**解决方案**：
```bash
# 提高IoU阈值，保留更多框
uv run python3 person_tracking.py --iou 0.7
```

### 问题3：跟踪ID频繁变化

**症状**：
```
帧 1: ID=1, ID=2
帧 2: ID=3, ID=4  # ID变了！
```

**可能原因**：
- NMS过于严格，删除了有效框
- 检测不稳定

**解决方案**：
```bash
# 提高IoU阈值，保留更多框
uv run python3 person_tracking.py --iou 0.6

# 同时降低置信度阈值
uv run python3 person_tracking.py --iou 0.6 --conf 0.2
```

## 参数组合建议

### 高质量视频
```bash
uv run python3 person_tracking.py \
  --model yolov8m.pt \
  --conf 0.5 \
  --iou 0.5
```

### 低质量视频
```bash
uv run python3 person_tracking.py \
  --model yolov8s.pt \
  --conf 0.2 \
  --iou 0.7
```

### 密集人群
```bash
uv run python3 person_tracking.py \
  --model yolov8l.pt \
  --conf 0.4 \
  --iou 0.3
```

### 稀疏场景
```bash
uv run python3 person_tracking.py \
  --model yolov8s.pt \
  --conf 0.3 \
  --iou 0.7
```

### 实时处理
```bash
uv run python3 person_tracking.py \
  --model yolov8n.pt \
  --conf 0.4 \
  --iou 0.5
```

## 调试技巧

### 1. 对比测试

```bash
# 测试不同IoU阈值
uv run python3 person_tracking.py --iou 0.3 --debug > result_0.3.txt
uv run python3 person_tracking.py --iou 0.5 --debug > result_0.5.txt
uv run python3 person_tracking.py --iou 0.7 --debug > result_0.7.txt

# 对比结果
diff result_0.3.txt result_0.5.txt
```

### 2. 渐进调优

```bash
# 从默认值开始
uv run python3 person_tracking.py --iou 0.5

# 如果重复框多，降低阈值
uv run python3 person_tracking.py --iou 0.3

# 如果检测框丢失，提高阈值
uv run python3 person_tracking.py --iou 0.7
```

### 3. 场景适配

| 场景特征 | 推荐IoU | 推荐Conf | 说明 |
|----------|---------|-----------|------|
| 人群密集 | 0.2-0.4 | 0.4-0.6 | 严格去重 |
| 人群稀疏 | 0.6-0.8 | 0.2-0.4 | 宽松去重 |
| 多人重叠 | 0.3-0.5 | 0.3-0.5 | 平衡设置 |
| 远距离 | 0.7-0.9 | 0.1-0.3 | 避免漏检 |

## 性能影响

### IoU阈值对性能的影响

| IoU值 | 检测框数量 | 处理速度 | 精度 | 适用场景 |
|-------|------------|----------|------|----------|
| 0.1-0.3 | 少 | 快 | 高 | 密集人群 |
| 0.4-0.6 | 中等 | 中等 | 中等 | 一般场景 |
| 0.7-0.9 | 多 | 慢 | 低 | 稀疏场景 |

### 优化建议

1. **速度优先**：使用较高的IoU阈值（0.7+）
2. **精度优先**：使用较低的IoU阈值（0.3-）
3. **平衡设置**：使用中等IoU阈值（0.4-0.6）

## 总结

NMS参数调优的关键：

1. **观察现象**：重复框多还是检测框丢失？
2. **调整方向**：重复框多→降低IoU，检测框丢失→提高IoU
3. **验证效果**：使用调试模式观察结果
4. **场景适配**：根据具体场景选择合适的参数组合

记住：**没有万能的参数**，需要根据具体场景和需求调整！
