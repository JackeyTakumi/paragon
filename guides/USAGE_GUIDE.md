# 使用指南

## 快速开始

### 步骤1：安装依赖

首次使用前，需要安装所有依赖：

```bash
# 使用 uv（推荐，更快）
uv pip install -e .

# 或使用 pip
pip install -e .
```

### 步骤2：准备输入视频

将你的视频文件放在 `data/` 目录下，命名为 `demo_1min.mp4`，或者使用自定义路径。

```bash
# 确保视频文件存在
ls data/demo_1min.mp4
```

### 步骤3：运行跟踪程序

#### 方式1：使用快速运行脚本（最简单）

```bash
./run_tracking.sh
```

#### 方式2：使用默认参数

```bash
python3 person_tracking.py
```

#### 方式3：自定义参数

```bash
python3 person_tracking.py \
  --input data/your_video.mp4 \
  --output output/result.mp4 \
  --csv output/results.csv \
  --model yolov8s.pt \
  --conf 0.4
```

## 参数详解

### --input (输入视频)
- **类型**: 字符串
- **默认值**: `data/demo_1min.mp4`
- **说明**: 输入视频文件的路径
- **示例**: 
  ```bash
  --input /path/to/your/video.mp4
  ```

### --output (输出视频)
- **类型**: 字符串
- **默认值**: `output/tracked_video.mp4`
- **说明**: 输出视频文件的路径（带检测框和ID）
- **示例**: 
  ```bash
  --output results/tracked.mp4
  ```

### --csv (CSV输出)
- **类型**: 字符串
- **默认值**: `output/tracking_results.csv`
- **说明**: 输出CSV文件的路径（包含跟踪统计信息）
- **示例**: 
  ```bash
  --csv results/tracking.csv
  ```

### --model (YOLO模型)
- **类型**: 字符串
- **默认值**: `yolov8n.pt`
- **说明**: 选择使用的YOLO模型
- **可选值**:
  - `yolov8n.pt`: 最快，适合实时处理（精度较低）
  - `yolov8s.pt`: 平衡速度和精度
  - `yolov8m.pt`: 中等精度和速度
  - `yolov8l.pt`: 高精度（较慢）
  - `yolov8x.pt`: 最高精度（最慢）
- **示例**: 
  ```bash
  --model yolov8m.pt
  ```

### --conf (置信度阈值)
- **类型**: 浮点数
- **默认值**: `0.3`
- **范围**: 0.0 ~ 1.0
- **说明**: 检测置信度阈值，值越高则检测越严格
- **建议**:
  - `0.2-0.3`: 适合远距离或模糊场景
  - `0.4-0.5`: 标准场景
  - `0.6+`: 高质量视频或近距离场景
- **示例**: 
  ```bash
  --conf 0.5
  ```

## 输出说明

### 1. 视频输出

处理后的视频将包含：
- ✅ 绿色边界框标注每个检测到的人物
- ✅ 边界框右上角显示唯一的跟踪ID
- ✅ 跟踪ID在整个视频中保持一致

### 2. CSV输出

CSV文件记录了每个人物的完整轨迹信息：

| 列名 | 说明 | 示例 |
|------|------|------|
| `trace_id` | 人物的唯一跟踪ID | 1, 2, 3... |
| `start_time` | 首次出现时间 | 00:00:02.100 |
| `end_time` | 最后出现时间 | 00:00:45.533 |
| `duration` | 持续时间 | 00:00:43.433 |
| `start_frame` | 首次出现帧号 | 63 |
| `end_frame` | 最后出现帧号 | 1366 |
| `total_frames` | 总出现帧数 | 1304 |

**CSV示例**:
```csv
trace_id,start_time,end_time,duration,start_frame,end_frame,total_frames
1,00:00:00.033,00:00:58.967,00:00:58.934,1,1769,1769
2,00:00:02.100,00:00:45.533,00:00:43.433,63,1366,1304
3,00:00:15.500,00:00:30.200,00:00:14.700,465,906,441
```

## 实际应用场景

### 场景1：分析人流量

统计视频中出现的总人数：
```bash
python3 person_tracking.py --input store_video.mp4 --conf 0.4
# 查看CSV文件中的trace_id数量
```

### 场景2：安全监控

检测进入禁区的人员及停留时间：
```bash
python3 person_tracking.py --input security_cam.mp4 --model yolov8m.pt
# 分析CSV中的duration列
```

### 场景3：运动分析

分析运动员在场上的移动轨迹：
```bash
python3 person_tracking.py --input sports_game.mp4 --conf 0.5 --model yolov8l.pt
```

## 性能优化建议

### 处理速度慢？

1. **使用更小的模型**:
   ```bash
   --model yolov8n.pt  # 最快
   ```

2. **降低视频分辨率**（需要额外工具）:
   ```bash
   ffmpeg -i input.mp4 -vf scale=640:-1 input_small.mp4
   ```

3. **提高置信度阈值**（减少检测框数量）:
   ```bash
   --conf 0.5  # 或更高
   ```

### 检测精度不够？

1. **使用更大的模型**:
   ```bash
   --model yolov8l.pt  # 或 yolov8x.pt
   ```

2. **降低置信度阈值**:
   ```bash
   --conf 0.2  # 捕获更多目标
   ```

3. **确保视频质量良好**（清晰度、光照等）

## 常见问题

### Q1: 首次运行时下载模型很慢？

A: YOLO模型会在首次使用时自动下载。如果下载慢，可以：
- 使用代理/VPN
- 手动下载模型文件并放在工作目录

### Q2: 跟踪ID频繁变化？

A: 这可能是因为：
- 置信度阈值过高，导致检测不稳定
- 视频质量较差或遮挡严重
- 解决方法：降低 `--conf` 值或使用更好的模型

### Q3: 检测不到远处的人？

A: 
- 使用更大的模型（如 `yolov8l.pt`）
- 降低置信度阈值（如 `--conf 0.2`）
- 提高输入视频分辨率

### Q4: 内存不足？

A:
- 使用更小的模型（`yolov8n.pt`）
- 降低视频分辨率
- 分批处理长视频

## 进阶技巧

### 批量处理多个视频

创建批处理脚本：
```bash
#!/bin/bash
for video in data/*.mp4; do
  filename=$(basename "$video" .mp4)
  python3 person_tracking.py \
    --input "$video" \
    --output "output/${filename}_tracked.mp4" \
    --csv "output/${filename}_results.csv"
done
```

### 与其他工具集成

处理后的CSV可以轻松导入到：
- Excel/Google Sheets 进行分析
- Python Pandas 进行数据处理
- 数据可视化工具（Tableau, Power BI等）

## 技术细节

### YOLOv8
- **论文**: [YOLOv8 Documentation](https://docs.ultralytics.com/)
- **特点**: 实时目标检测，高精度
- **类别**: 只检测"人"（COCO数据集的class 0）

### ByteTrack
- **论文**: [ByteTrack: Multi-Object Tracking by Associating Every Detection Box](https://arxiv.org/abs/2110.06864)
- **特点**: 高性能多目标跟踪算法
- **优势**: 能处理遮挡和快速移动的目标

## 许可证与引用

如果你在研究中使用此项目，请引用：
- YOLOv8: Ultralytics
- ByteTrack: [arxiv:2110.06864](https://arxiv.org/abs/2110.06864)

