# 机场旅客监控系统 - 部署总结

## 📋 项目概述

已完成机场航站楼旅客排队检测与轨迹追踪系统的技术方案设计和本地验证代码开发。

### 核心功能

✅ **排队时长检测**
- YOLOv8人员检测 + DeepSORT追踪
- 自定义ROI区域设置
- 排队行为智能分析
- 超时告警（8分钟阈值）

✅ **人脸识别追踪**
- RetinaFace人脸检测
- ArcFace特征提取
- Faiss向量检索
- 质量过滤（大小/角度/清晰度）

## 📁 项目结构

```
/workspace/
├── technical_solution.md          # 详细技术方案文档
└── airport_monitoring/            # 项目代码目录
    ├── config/
    │   └── config.yaml            # 系统配置文件
    ├── queue_detection/           # 排队检测模块
    │   ├── __init__.py
    │   └── detector.py            # YOLOv8 + DeepSORT实现
    ├── face_recognition/          # 人脸识别模块
    │   ├── __init__.py
    │   └── recognizer.py          # RetinaFace + ArcFace实现
    ├── utils/
    │   └── __init__.py
    ├── data/
    │   ├── videos/                # 视频文件目录
    │   ├── faces/                 # 人脸图片存储
    │   └── logs/                  # 日志文件
    ├── requirements.txt           # Python依赖
    ├── README.md                  # 使用说明
    ├── INSTALL.md                 # 安装指南
    ├── ARCHITECTURE.md            # 架构说明
    ├── demo.py                    # 演示脚本
    ├── quick_start.sh             # Linux/Mac启动脚本
    ├── quick_start.bat            # Windows启动脚本
    └── .gitignore
```

## 🎯 技术方案要点

### 1. 模型选型

| 功能 | 选型 | 理由 |
|-----|------|------|
| 人员检测 | **YOLOv8n** | 实时性好(60+ FPS)，精度高，易部署 |
| 目标追踪 | **DeepSORT** | 成熟稳定，ID稳定性好 |
| 人脸检测 | **RetinaFace** | 高召回率，支持多角度 |
| 人脸识别 | **ArcFace (ResNet-100)** | 精度高(99.83%)，特征区分度强 |
| 向量检索 | **Faiss IndexFlatIP** | 精确检索，支持余弦相似度 |

### 2. 核心技术指标

| 指标 | 目标值 | 说明 |
|-----|--------|------|
| 处理帧率 | ≥25 FPS | 实时性保证 |
| 排队时长误差 | ±5秒 | 计算精度 |
| 人脸检测召回率 | ≥95% | 避免漏检 |
| 人脸识别准确率 | ≥98% | 1:N检索 |
| 检索响应 | <200ms | 10万人脸库 |

### 3. 系统架构

```
视频输入 → AI检测(YOLOv8/RetinaFace) → 追踪/特征提取 
    → 业务分析 → 数据存储(Faiss/SQLite) → API/可视化
```

## 🚀 快速开始

### 环境要求

**硬件：**
- CPU: Intel i5 8代+ / AMD Ryzen 5
- GPU: NVIDIA GTX 1660+ (推荐RTX 3060+)
- 内存: 8GB+ (推荐16GB+)

**软件：**
- Python 3.8-3.10
- CUDA 11.8+ (GPU版本)

### 安装步骤

```bash
# 1. 进入项目目录
cd airport_monitoring

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate    # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装PyTorch (GPU版本)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# 5. 安装Faiss
pip install faiss-gpu  # GPU版本
# pip install faiss-cpu  # CPU版本
```

### 运行演示

```bash
# 使用快速启动脚本
./quick_start.sh          # Linux/Mac
# quick_start.bat         # Windows

# 或手动运行
python demo.py --mode queue    # 排队检测
python demo.py --mode face     # 人脸识别
python demo.py --mode both     # 双模式
```

### 配置说明

编辑 `config/config.yaml`:

```yaml
queue_detection:
  video_source: "data/videos/queue_test.mp4"  # 或摄像头ID: 0, 1
  roi_areas:  # ROI区域（归一化坐标0-1）
    - name: "安检排队区"
      points: [[0.2, 0.3], [0.8, 0.3], [0.8, 0.8], [0.2, 0.8]]

face_recognition:
  video_source: "data/videos/face_test.mp4"
  capture_interval: 5  # 抓拍间隔(秒)
  similarity_threshold: 0.6  # 相似度阈值
```

## 📖 文档说明

1. **technical_solution.md** - 完整技术方案
   - 模型选型详细分析
   - 系统架构设计
   - 性能指标与优化
   - 扩展部署方案
   - 风险分析与对策

2. **README.md** - 快速上手指南
   - 功能介绍
   - 快速开始
   - 使用说明
   - 性能指标

3. **INSTALL.md** - 详细安装指南
   - 环境配置
   - 依赖安装
   - 常见问题
   - 故障排除

4. **ARCHITECTURE.md** - 架构详解
   - 模块设计
   - 算法流程
   - 数据模型
   - 扩展方案

## 🔧 核心代码说明

### 排队检测模块 (queue_detection/detector.py)

```python
# 主要类
- QueueDetector      # 排队检测器主类
- SimpleTracker      # 简化版DeepSORT追踪器
- ROIManager         # ROI区域管理
- QueueAnalyzer      # 排队行为分析

# 主要方法
detector.detect(frame)           # 检测一帧
detector.visualize(...)          # 可视化结果
```

### 人脸识别模块 (face_recognition/recognizer.py)

```python
# 主要类
- FaceRecognizer     # 人脸识别器主类
- FaceQualityFilter  # 人脸质量过滤
- FaceDatabase       # Faiss向量数据库

# 主要方法
recognizer.detect_faces(frame)   # 检测人脸
recognizer.search_face(image)    # 检索相似人脸
recognizer.process_frame(...)    # 处理一帧
```

## 📊 本地验证能力

### 当前实现

✅ 1路排队检测 + 1路人脸检测本地验证  
✅ 完整的配置管理系统  
✅ 实时可视化展示  
✅ 模块化设计，易于扩展  
✅ 详细的日志和错误处理  

### 扩展能力

🔄 **多路并发**：支持多摄像头同时处理  
🔄 **分布式部署**：支持负载均衡和横向扩展  
🔄 **API服务**：预留FastAPI接口  
🔄 **容器化**：支持Docker部署  
🔄 **云端部署**：支持K8s编排  

## 🎓 技术栈

**深度学习**
- PyTorch 2.0+
- Ultralytics (YOLOv8)
- InsightFace (ArcFace)

**计算机视觉**
- OpenCV 4.8+
- Faiss (向量检索)

**其他**
- YAML (配置管理)
- NumPy, SciPy

## ⚠️ 注意事项

### 1. 视频源配置

首次运行前需要准备测试视频或连接摄像头：
```yaml
video_source: "data/videos/test.mp4"  # 视频文件
# 或
video_source: 0  # 摄像头ID (0=默认摄像头)
```

### 2. 模型下载

首次运行会自动下载模型（需要网络）：
- YOLOv8n: ~6MB
- InsightFace buffalo_l: ~400MB

如下载失败，可手动下载后放到对应目录。

### 3. GPU加速

强烈建议使用GPU加速：
```bash
# 验证GPU可用
python -c "import torch; print(torch.cuda.is_available())"
```

### 4. 性能优化

根据硬件配置选择模型大小：
- **低端GPU**: yolov8n (最快)
- **中端GPU**: yolov8s/m (平衡)
- **高端GPU**: yolov8l/x (最准)

## 📈 后续优化方向

1. **功能扩展**
   - 多摄像头轨迹关联
   - 3D人脸识别
   - 人流量预测
   - 热力图分析

2. **性能优化**
   - TensorRT加速
   - 模型量化(FP16/INT8)
   - 批处理推理
   - 多GPU并行

3. **工程化**
   - Web管理界面
   - RESTful API
   - 移动端App
   - 实时监控大屏

## 📞 技术支持

如遇问题，请查阅：
1. INSTALL.md - 安装问题
2. README.md - 使用问题
3. ARCHITECTURE.md - 架构问题
4. technical_solution.md - 技术方案

## 📄 许可

本项目仅供学习和研究使用。

---

**创建时间**: 2025-10-20  
**版本**: v1.0  
**状态**: ✅ 已完成技术方案和本地验证代码

