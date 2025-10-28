# 项目结构说明 📁

## 目录结构

```
paragon/
├── 📁 data/                    # 视频数据目录
│   ├── demo_origin.mp4         # 原始视频文件
│   ├── demo_1min.mp4           # 1分钟测试视频
│   └── demo_10s.mp4            # 10秒测试视频
│
├── 📁 models/                  # YOLO模型目录
│   ├── yolov8n.pt             # 轻量级模型（6MB）
│   ├── yolov8s.pt             # 平衡模型（22MB）
│   ├── yolov8m.pt             # 高精度模型（50MB）
│   └── yolov8l.pt             # 最高精度模型（87MB）
│
├── 📁 output/                  # 输出结果目录
│   ├── tracked_video.mp4       # 处理后的视频
│   └── tracking_results.csv     # 跟踪结果CSV
│
├── 📁 scripts/                 # 工具脚本目录
│   ├── video_editor.py         # 视频剪辑工具
│   └── model_manager.py        # 模型管理工具
│
├── 📁 guides/                  # 文档指南目录
│   ├── DEBUG_GUIDE.md          # 调试指南
│   ├── NMS_GUIDE.md            # NMS参数指南
│   ├── QUICKSTART.md           # 快速开始
│   └── USAGE_GUIDE.md          # 使用指南
│
├── 📄 person_tracking.py       # 主程序
├── 📄 verify_installation.py  # 依赖验证脚本
├── 📄 manage_models.sh         # 模型管理脚本
├── 📄 pyproject.toml           # 项目配置
├── 📄 README.md                # 项目说明
└── 📄 PROJECT_SUMMARY.md       # 项目总结
```

## 文件说明

### 核心程序
- **person_tracking.py**: 主程序，实现人物检测和跟踪
- **verify_installation.py**: 检查依赖是否正确安装

### 工具脚本
- **scripts/video_editor.py**: 视频剪辑工具，支持自定义时长
- **scripts/model_manager.py**: 模型管理工具，下载和管理YOLO模型

### 快速脚本
- **manage_models.sh**: 模型管理快速脚本
- **trim_video.sh**: 视频剪辑快速脚本（如果存在）

### 数据目录
- **data/**: 存储输入视频文件
- **models/**: 存储YOLO模型文件
- **output/**: 存储处理结果

### 文档目录
- **guides/**: 详细的使用指南和调试文档

## 模型管理

### 模型文件位置
所有YOLO模型文件存储在 `models/` 目录中，程序会自动检测模型路径。

### 模型下载
```bash
# 下载指定模型
uv run python3 scripts/model_manager.py download --model yolov8s.pt

# 列出已安装模型
uv run python3 scripts/model_manager.py list

# 检查模型是否存在
uv run python3 scripts/model_manager.py check --model yolov8n.pt
```

### 模型选择建议
- **yolov8n.pt**: 快速测试，实时处理
- **yolov8s.pt**: 平衡选择，推荐日常使用
- **yolov8m.pt**: 高质量输出
- **yolov8l.pt**: 最高精度，研究用途

## 工作流程

### 1. 准备数据
```bash
# 将原始视频放入data目录
cp your_video.mp4 data/demo_origin.mp4

# 剪辑为测试视频
uv run python3 scripts/video_editor.py --input data/demo_origin.mp4 --output data/demo_10s.mp4 --duration 10
```

### 2. 模型准备
```bash
# 检查模型状态
./manage_models.sh

# 下载所需模型
uv run python3 scripts/model_manager.py download --model yolov8s.pt
```

### 3. 运行检测
```bash
# 基本检测
uv run python3 person_tracking.py --input data/demo_10s.mp4

# 调试模式
uv run python3 person_tracking.py --input data/demo_10s.mp4 --debug

# 自定义参数
uv run python3 person_tracking.py --input data/demo_10s.mp4 --model yolov8s.pt --conf 0.4 --iou 0.5
```

### 4. 查看结果
```bash
# 查看输出视频
open output/tracked_video.mp4

# 查看跟踪结果
cat output/tracking_results.csv
```

## 目录权限

### 可写目录
- `data/`: 存储输入视频
- `models/`: 存储模型文件
- `output/`: 存储处理结果

### 只读目录
- `scripts/`: 工具脚本
- `guides/`: 文档文件

## 版本控制

### 包含在Git中
- 源代码文件
- 配置文件
- 文档文件
- 小模型文件（yolov8n.pt）

### 忽略的文件
- 大模型文件（>10MB）
- 输出结果文件
- 临时文件
- 用户数据文件

## 扩展说明

### 添加新模型
1. 将模型文件放入 `models/` 目录
2. 使用模型管理工具验证
3. 在代码中指定模型名称

### 添加新功能
1. 在 `scripts/` 目录添加工具脚本
2. 更新文档说明
3. 测试功能完整性

### 自定义配置
1. 修改 `pyproject.toml` 添加依赖
2. 更新 `.gitignore` 调整忽略规则
3. 修改文档说明新功能
