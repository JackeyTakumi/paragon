# 人物检测与跟踪系统

基于 YOLOv8 + ByteTrack 的视频人物检测和跟踪项目。

## 功能特性

- 🎯 使用 YOLOv8 进行高精度人物检测
- 🔍 使用 ByteTrack 算法进行多目标跟踪
- 📹 输出带有检测框和跟踪ID的视频
- 📊 生成包含每个人物轨迹时间信息的CSV文件

## 安装依赖

```bash
# 使用 uv 安装依赖（推荐）
uv pip install -e .

# 或使用 pip
pip install -e .
```

## 模型管理

项目使用 `models/` 目录存储YOLO模型文件，支持自动模型路径检测：

### 快速模型管理

```bash
# 查看模型状态
./manage_models.sh

# 下载模型
uv run python3 scripts/model_manager.py download --model yolov8n.pt

# 列出已安装模型
uv run python3 scripts/model_manager.py list

# 检查模型是否存在
uv run python3 scripts/model_manager.py check --model yolov8n.pt
```

### 模型文件结构

```
models/
├── yolov8n.pt    # 最快模型（约6MB）
├── yolov8s.pt    # 平衡模型（约22MB）
├── yolov8m.pt    # 高精度模型（约50MB）
└── yolov8l.pt    # 最高精度模型（约87MB）
```

### 模型选择建议

| 模型 | 大小 | 速度 | 精度 | 适用场景 |
|------|------|------|------|----------|
| yolov8n.pt | 6MB | ⚡⚡⚡⚡⚡ | ⭐⭐⭐ | 实时处理、快速测试 |
| yolov8s.pt | 22MB | ⚡⚡⚡⚡ | ⭐⭐⭐⭐ | 平衡场景（推荐） |
| yolov8m.pt | 50MB | ⚡⚡⚡ | ⭐⭐⭐⭐ | 高质量输出 |
| yolov8l.pt | 87MB | ⚡⚡ | ⭐⭐⭐⭐⭐ | 最高精度 |

## 使用方法

### 基本用法

```bash
# 查看可用模型
uv run python3 person_tracking.py --list-models

# 使用默认模型（自动从models/目录加载）
uv run python3 person_tracking.py --input data/demo_1min.mp4

# 指定模型文件
uv run python3 person_tracking.py --input data/demo_1min.mp4 --model yolov8s.pt
```

### 配置文件使用

```bash
# 使用场景配置（推荐）
uv run python3 person_tracking.py --scenario crowd --input data/demo_1min.mp4
uv run python3 person_tracking.py --scenario sparse --input data/demo_1min.mp4
uv run python3 person_tracking.py --scenario fast_motion --input data/demo_1min.mp4

# 使用自定义配置文件
uv run python3 person_tracking.py --config conf/default.yaml --input data/demo_1min.mp4

# 查看配置管理器
./conf_manager.sh
```

### 抽帧检测使用

```bash
# 使用默认5抽1
uv run python3 person_tracking.py --input data/demo_1min.mp4

# 自定义抽帧间隔
uv run python3 person_tracking.py --frame-skip 3 --input data/demo_1min.mp4  # 3抽1
uv run python3 person_tracking.py --frame-skip 10 --input data/demo_1min.mp4 # 10抽1

# 每帧都检测（最高精度）
uv run python3 person_tracking.py --frame-skip 1 --input data/demo_1min.mp4

# 场景配置自动应用抽帧设置
uv run python3 person_tracking.py --scenario crowd --input data/demo_1min.mp4    # 3抽1
uv run python3 person_tracking.py --scenario realtime --input data/demo_1min.mp4 # 10抽1
uv run python3 person_tracking.py --scenario high_accuracy --input data/demo_1min.mp4 # 1抽1
```

### 完整参数

```bash
uv run python3 person_tracking.py \
  --input data/demo_1min.mp4 \
  --output output/tracked_video.mp4 \
  --csv output/tracking_results.csv \
  --model yolov8n.pt \
  --conf 0.3 \
  --iou 0.5 \
  --debug
```

### 参数说明

- `--input`: 输入视频路径（默认：`data/demo_1min.mp4`）
- `--output`: 输出视频路径（默认：`output/tracked_video.mp4`）
- `--csv`: 输出CSV文件路径（默认：`output/tracking_results.csv`）
- `--model`: YOLO模型选择（默认：`yolov8n.pt`）
  - `yolov8n.pt`: 最快，精度较低
  - `yolov8s.pt`: 平衡
  - `yolov8m.pt`: 精度较高，速度较慢
  - `yolov8l.pt` / `yolov8x.pt`: 最高精度，速度最慢
- `--conf`: 检测置信度阈值（默认：0.3）
- `--iou`: NMS的IoU阈值，用于去除重复检测框（默认：0.5）
- `--debug`: 显示检测调试信息（可选）

### ByteTrack跟踪参数

- `--track-thresh`: ByteTrack跟踪阈值（0.1-1.0，默认0.5）
- `--track-buffer`: ByteTrack跟踪缓冲区大小（10-100，默认30）
- `--match-thresh`: ByteTrack匹配阈值（0.1-1.0，默认0.8）
- `--frame-rate`: 视频帧率（10-60，默认30）
- `--frame-skip`: 抽帧间隔（5表示5抽1，即每5帧检测1次，1表示每帧都检测，默认5）

**注意**: 当前版本中，ByteTrack参数会被接收和显示，但实际使用默认的ByteTrack配置。这些参数为将来的功能扩展预留。

### 抽帧检测功能

为了提升处理效率，系统支持抽帧检测功能：

| 抽帧间隔 | 检测频率 | 效率提升 | 适用场景 |
|----------|----------|----------|----------|
| 1 | 每帧检测 | 0% | 高精度场景 |
| 2 | 每2帧检测1次 | 50% | 快速运动场景 |
| 3 | 每3帧检测1次 | 66.7% | 密集人群场景 |
| 5 | 每5帧检测1次 | 80% | 一般场景（默认） |
| 8 | 每8帧检测1次 | 87.5% | 稀疏场景 |
| 10 | 每10帧检测1次 | 90% | 实时处理场景 |

## 配置文件系统

项目使用 `conf/` 目录存储所有配置文件，支持场景化配置管理。

### 配置文件结构

```
conf/
├── default.yaml        # 默认配置
├── bytetrack.yaml      # ByteTrack参数配置
├── models.yaml         # 模型配置
├── scenarios.yaml      # 场景配置
├── paths.yaml          # 路径配置
└── debug.yaml          # 调试配置
```

### 场景配置

| 场景 | 描述 | 适用场景 |
|------|------|----------|
| `crowd` | 密集人群场景 | 人群密集、遮挡频繁 |
| `sparse` | 稀疏场景 | 目标较少、场景简单 |
| `fast_motion` | 快速运动场景 | 目标快速移动 |
| `occlusion` | 遮挡频繁场景 | 目标经常被遮挡 |
| `realtime` | 实时处理场景 | 需要实时处理 |
| `high_accuracy` | 高精度场景 | 需要高精度跟踪 |

### 配置管理

```bash
# 查看配置状态
./conf_manager.sh

# 查看场景配置
uv run python3 scripts/config_manager.py --scenario crowd

# 查看模型配置
uv run python3 scripts/config_manager.py --model yolov8s

# 列出所有场景
uv run python3 scripts/config_manager.py --list-scenarios

# 列出所有模型
uv run python3 scripts/config_manager.py --list-models
```

## 输出说明

### 1. 视频输出

输出的视频中会包含：
- 绿色的检测框标记每个人物
- 检测框右上角显示唯一的 `trace_id`

### 2. CSV输出

CSV文件包含以下列：
- `trace_id`: 人物跟踪ID（唯一标识符）
- `start_time`: 首次出现时间（格式：HH:MM:SS.mmm）
- `end_time`: 最后出现时间（格式：HH:MM:SS.mmm）
- `duration`: 持续时间（格式：HH:MM:SS.mmm）
- `start_frame`: 首次出现帧号
- `end_frame`: 最后出现帧号
- `total_frames`: 总出现帧数

示例：
```csv
trace_id,start_time,end_time,duration,start_frame,end_frame,total_frames
1,00:00:00.033,00:00:58.967,00:00:58.934,1,1769,1769
2,00:00:02.100,00:00:45.533,00:00:43.433,63,1366,1304
```

## 项目结构

```
.
├── person_tracking.py      # 主程序
├── pyproject.toml          # 项目配置和依赖
├── README.md              # 说明文档
├── data/                  # 输入视频目录
│   └── demo_1min.mp4     # 示例视频
└── output/               # 输出目录
    ├── tracked_video.mp4 # 处理后的视频
    └── tracking_results.csv # 跟踪结果CSV
```

## 技术栈

- **YOLOv8**: 最新的YOLO目标检测算法
- **ByteTrack**: 高性能多目标跟踪算法
- **OpenCV**: 视频处理
- **Pandas**: 数据处理和CSV导出

## 调试功能

### 精度诊断

如果检测精度不理想，可以使用调试模式分析问题：

```bash
# 调试模式运行
uv run python3 person_tracking.py --debug

# 或使用调试脚本
./run_debug.sh
```

调试模式会显示：
- 每帧的检测结果和置信度
- 检测框位置和跟踪ID
- 详细的精度分析报告
- 优化建议

### 精度优化建议

根据调试报告的建议：
- **检测率低**：降低 `--conf` 阈值或使用更大的模型
- **置信度低**：提高 `--conf` 阈值或使用更大的模型
- **重复检测框多**：降低 `--iou` 阈值（如0.3）
- **检测框丢失**：提高 `--iou` 阈值（如0.7）
- **跟踪不稳定**：检查视频质量和光照条件

### NMS参数调优

NMS（Non-Maximum Suppression）用于去除重复的检测框：

| IoU阈值 | 效果 | 适用场景 |
|---------|------|----------|
| 0.1-0.3 | 严格去重，保留更多框 | 密集人群，多人重叠 |
| 0.4-0.6 | 平衡去重（默认0.5） | 一般场景 |
| 0.7-0.9 | 宽松去重，保留更多框 | 稀疏场景，避免漏检 |

**调优建议**：
- 如果看到很多重叠的检测框 → 降低 `--iou` 值
- 如果检测框经常丢失 → 提高 `--iou` 值

## 视频剪辑工具

项目包含一个视频剪辑工具，可以将长视频剪辑为短视频用于测试：

### 快速剪辑（10秒）

```bash
# 使用快速脚本
./trim_video.sh

# 或手动运行
uv run python3 scripts/video_editor.py
```

### 自定义剪辑

```bash
# 剪辑到指定时长
uv run python3 scripts/video_editor.py \
  --input your_video.mp4 \
  --output data/test_30s.mp4 \
  --duration 30

# 查看帮助
uv run python3 scripts/video_editor.py --help
```

### 参数说明

- `--input`: 输入视频文件路径（默认：demo.mp4）
- `--output`: 输出视频文件路径（默认：data/demo_10s.mp4）
- `--duration`: 保留时长，单位秒（默认：10）

## 注意事项

1. 首次运行时，程序会自动下载YOLOv8模型文件
2. 确保输入视频文件存在于指定路径
3. 输出目录会自动创建（如果不存在）
4. 处理较长视频时可能需要较长时间，请耐心等待
5. 使用 `--debug` 模式会显示大量信息，建议先用短视频测试
6. 建议先用视频剪辑工具创建短视频进行测试