# 调试指南 🔍

## 概述

当检测精度不理想时，使用调试功能可以帮你诊断问题所在。

## 快速开始

### 方法1：使用调试脚本（推荐）

```bash
./run_debug.sh
```

### 方法2：手动运行调试模式

```bash
uv run python3 person_tracking.py --debug
```

### 方法3：自定义调试参数

```bash
uv run python3 person_tracking.py \
  --input data/your_video.mp4 \
  --output output/debug_video.mp4 \
  --csv output/debug_results.csv \
  --model yolov8s.pt \
  --conf 0.3 \
  --iou 0.5 \
  --debug
```

## 调试输出解读

### 1. 实时检测信息

```
帧 1: 检测到 2 个目标
  目标 1: 置信度=0.856, 位置=(100,150,200,300), ID=1
  目标 2: 置信度=0.742, 位置=(300,200,400,350), ID=2

帧 2: 检测到 2 个目标
  目标 1: 置信度=0.823, 位置=(105,155,205,305), ID=1
  目标 2: 置信度=0.698, 位置=(305,205,405,355), ID=2
```

**解读**：
- `置信度`：检测的可靠性（0-1，越高越好）
- `位置`：检测框坐标 (x1,y1,x2,y2)
- `ID`：跟踪ID（应该保持一致）

### 2. 精度分析报告

```
🔍 检测精度分析报告
============================================================
📊 总体统计:
  总帧数: 1800
  有检测的帧数: 1650 (91.7%)
  无检测的帧数: 150 (8.3%)
  总检测次数: 3240
  平均每帧检测数: 1.96

🎯 置信度分布:
  高置信度 (>0.7): 2100 (64.8%)
  中置信度 (0.3-0.7): 1000 (30.9%)
  低置信度 (<0.3): 140 (4.3%)

📈 置信度统计:
  平均置信度: 0.723
  中位数置信度: 0.756
  最高置信度: 0.987
  最低置信度: 0.156
  标准差: 0.142

💡 精度诊断建议:
  ✅ 检测质量良好！
```

## 常见问题诊断

### 问题1：检测率低（<50%）

**症状**：
```
有检测的帧数: 500 (25.0%)
无检测的帧数: 1500 (75.0%)
```

**原因**：
- 置信度阈值过高
- 模型太小
- 视频质量差

**解决方案**：
```bash
# 降低置信度阈值
uv run python3 person_tracking.py --conf 0.2

# 使用更大的模型
uv run python3 person_tracking.py --model yolov8s.pt

# 降低NMS阈值（保留更多检测框）
uv run python3 person_tracking.py --iou 0.3

# 组合使用
uv run python3 person_tracking.py --model yolov8s.pt --conf 0.2 --iou 0.3
```

### 问题2：置信度普遍较低

**症状**：
```
高置信度 (>0.7): 200 (10.0%)
中置信度 (0.3-0.7): 1500 (75.0%)
低置信度 (<0.3): 300 (15.0%)
平均置信度: 0.456
```

**原因**：
- 视频质量差（模糊、光照不足）
- 人物距离太远
- 模型不适合当前场景

**解决方案**：
```bash
# 使用更大的模型
uv run python3 person_tracking.py --model yolov8m.pt

# 提高置信度阈值（过滤低质量检测）
uv run python3 person_tracking.py --conf 0.5

# 组合使用
uv run python3 person_tracking.py --model yolov8l.pt --conf 0.4
```

### 问题3：跟踪ID频繁变化

**症状**：
```
帧 1: ID=1, ID=2
帧 2: ID=3, ID=4  # ID变了！
帧 3: ID=1, ID=5  # ID又变了！
```

**原因**：
- 人物被遮挡
- 检测不稳定
- 视频帧率低

**解决方案**：
```bash
# 使用更稳定的模型
uv run python3 person_tracking.py --model yolov8m.pt

# 调整置信度阈值
uv run python3 person_tracking.py --conf 0.4
```

### 问题4：重复检测框过多

**症状**：
```
帧 1: 检测到 3 个目标
  目标 1: 置信度=0.856, 位置=(100,150,200,300), ID=1
  目标 2: 置信度=0.823, 位置=(105,155,205,305), ID=2  # 与目标1重叠
  目标 3: 置信度=0.742, 位置=(300,200,400,350), ID=3
```

**原因**：
- NMS阈值过高，没有有效去除重复框
- 密集人群场景
- 检测算法产生多个相近的框

**解决方案**：
```bash
# 降低NMS阈值（更严格去重）
uv run python3 person_tracking.py --iou 0.3

# 提高置信度阈值
uv run python3 person_tracking.py --conf 0.5

# 组合使用
uv run python3 person_tracking.py --conf 0.5 --iou 0.3
```

### 问题5：检测框丢失

**症状**：
```
帧 1: 检测到 2 个目标
帧 2: 检测到 1 个目标  # 少了一个！
帧 3: 检测到 2 个目标
```

**原因**：
- NMS阈值过低，误删了有效检测框
- 检测不稳定
- 人物被遮挡

**解决方案**：
```bash
# 提高NMS阈值（保留更多框）
uv run python3 person_tracking.py --iou 0.7

# 降低置信度阈值
uv run python3 person_tracking.py --conf 0.2

# 使用更稳定的模型
uv run python3 person_tracking.py --model yolov8m.pt
```

### 问题6：检测框位置不准确

**症状**：
```
目标 1: 置信度=0.856, 位置=(100,150,200,300), ID=1
# 检测框没有完全框住人物
```

**原因**：
- 模型精度不够
- 视频分辨率低
- 人物姿态复杂

**解决方案**：
```bash
# 使用高精度模型
uv run python3 person_tracking.py --model yolov8l.pt

# 提高置信度阈值
uv run python3 person_tracking.py --conf 0.5
```

## 优化策略

### 1. 模型选择策略

| 场景 | 推荐模型 | 特点 |
|------|----------|------|
| 实时处理 | yolov8n.pt | 速度快，精度一般 |
| 平衡场景 | yolov8s.pt | 速度与精度平衡 |
| 高精度需求 | yolov8m.pt | 精度高，速度中等 |
| 最高精度 | yolov8l.pt | 精度最高，速度较慢 |

### 2. 置信度阈值调优

| 场景 | 推荐阈值 | 说明 |
|------|----------|------|
| 高质量视频 | 0.5-0.7 | 过滤误检 |
| 一般视频 | 0.3-0.5 | 平衡检测率和精度 |
| 低质量视频 | 0.2-0.3 | 提高检测率 |
| 远距离人物 | 0.1-0.3 | 检测小目标 |

### 3. NMS IoU阈值调优

| 场景 | 推荐阈值 | 说明 |
|------|----------|------|
| 密集人群 | 0.1-0.3 | 严格去重，避免重复框 |
| 一般场景 | 0.4-0.6 | 平衡去重（默认0.5） |
| 稀疏场景 | 0.7-0.9 | 宽松去重，避免漏检 |
| 多人重叠 | 0.2-0.4 | 保留重叠人物的检测框 |

### 4. 视频质量要求

**理想条件**：
- 分辨率：≥720p
- 帧率：≥15fps
- 光照：充足且均匀
- 人物：清晰可见，无严重遮挡

**改善建议**：
- 提高视频分辨率
- 改善光照条件
- 减少遮挡情况
- 保持稳定的拍摄角度

## 调试技巧

### 1. 分段测试

```bash
# 先用短视频测试
ffmpeg -i input.mp4 -t 10 -c copy test_10s.mp4
uv run python3 person_tracking.py --input test_10s.mp4 --debug
```

### 2. 参数对比

```bash
# 测试不同模型
uv run python3 person_tracking.py --model yolov8n.pt --debug > result_n.txt
uv run python3 person_tracking.py --model yolov8s.pt --debug > result_s.txt

# 对比结果
diff result_n.txt result_s.txt
```

### 3. 置信度分析

```bash
# 生成置信度分布图（需要额外脚本）
uv run python3 person_tracking.py --debug | grep "置信度=" > confidences.txt
```

## 性能优化

### 1. 处理速度优化

```bash
# 使用小模型
uv run python3 person_tracking.py --model yolov8n.pt

# 提高置信度阈值（减少检测数量）
uv run python3 person_tracking.py --conf 0.5
```

### 2. 精度优化

```bash
# 使用大模型
uv run python3 person_tracking.py --model yolov8l.pt

# 降低置信度阈值（增加检测数量）
uv run python3 person_tracking.py --conf 0.2
```

## 总结

调试功能帮助你：
1. **诊断问题**：了解检测和跟踪的具体表现
2. **优化参数**：根据分析结果调整模型和阈值
3. **验证效果**：确认优化后的效果
4. **持续改进**：基于数据驱动的优化

记住：**没有万能的参数**，需要根据具体场景调整！
