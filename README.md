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

## 使用方法

### 基本用法

```bash
python person_tracking.py --input data/demo_1min.mp4
```

### 完整参数

```bash
python person_tracking.py \
  --input data/demo_1min.mp4 \
  --output output/tracked_video.mp4 \
  --csv output/tracking_results.csv \
  --model yolov8n.pt \
  --conf 0.3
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

## 注意事项

1. 首次运行时，程序会自动下载YOLOv8模型文件
2. 确保输入视频文件存在于指定路径
3. 输出目录会自动创建（如果不存在）
4. 处理较长视频时可能需要较长时间，请耐心等待