# 安装指南

## 环境准备

### 1. 系统要求

**最低配置：**
- CPU: Intel i5 8代 或 AMD Ryzen 5
- 内存: 8GB RAM
- 存储: 50GB 可用空间
- 操作系统: Ubuntu 20.04+ / Windows 10/11 / macOS 11+

**推荐配置：**
- CPU: Intel i7 10代+ 或 AMD Ryzen 7
- GPU: NVIDIA RTX 3060+ (6GB+ VRAM)
- 内存: 16GB+ RAM
- 存储: 100GB+ SSD

### 2. 软件依赖

- Python 3.8, 3.9 或 3.10
- CUDA 11.8+ (如果使用GPU)
- Git

## 安装步骤

### Step 1: 克隆/进入项目

```bash
cd airport_monitoring
```

### Step 2: 创建虚拟环境（推荐）

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: 安装PyTorch

**GPU版本（推荐）:**
```bash
# CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

**CPU版本:**
```bash
pip install torch torchvision
```

验证安装：
```python
python -c "import torch; print(torch.__version__); print('CUDA:', torch.cuda.is_available())"
```

### Step 4: 安装项目依赖

```bash
pip install -r requirements.txt
```

### Step 5: 安装Faiss

**GPU版本（推荐）:**
```bash
pip install faiss-gpu
```

**CPU版本:**
```bash
pip install faiss-cpu
```

### Step 6: 下载模型（可选）

模型会在首次运行时自动下载，也可以手动下载：

**YOLOv8模型：**
```bash
# 会自动下载到 ~/.cache/ultralytics/
# yolov8n.pt (~6MB) - 最快
# yolov8s.pt (~22MB) - 平衡
# yolov8m.pt (~50MB) - 更准确
```

**InsightFace模型：**
```bash
# 会自动下载到 ~/.insightface/models/
# buffalo_l (~400MB)
```

手动下载（如果自动下载失败）：
```bash
# 创建目录
mkdir -p ~/.cache/ultralytics
mkdir -p ~/.insightface/models

# 从以下地址下载：
# YOLOv8: https://github.com/ultralytics/assets/releases
# InsightFace: https://github.com/deepinsight/insightface/releases
```

## 验证安装

### 检查依赖

```bash
python -c "
import torch
import cv2
import numpy as np
import yaml
print('✓ 基础依赖正常')

try:
    from ultralytics import YOLO
    print('✓ YOLOv8安装正常')
except:
    print('✗ YOLOv8未安装')

try:
    import insightface
    print('✓ InsightFace安装正常')
except:
    print('✗ InsightFace未安装')

try:
    import faiss
    print('✓ Faiss安装正常')
except:
    print('✗ Faiss未安装')

if torch.cuda.is_available():
    print(f'✓ GPU可用: {torch.cuda.get_device_name(0)}')
else:
    print('⚠ GPU不可用，将使用CPU模式')
"
```

### 运行测试

```bash
# 测试YOLOv8
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt'); print('YOLOv8加载成功')"

# 测试InsightFace
python -c "from insightface.app import FaceAnalysis; app = FaceAnalysis(); print('InsightFace初始化成功')"
```

## 常见问题

### Q1: torch安装失败
```bash
# 尝试使用国内镜像
pip install torch torchvision -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: CUDA版本不匹配
```bash
# 检查CUDA版本
nvidia-smi

# 安装对应版本的PyTorch
# 访问: https://pytorch.org/get-started/locally/
```

### Q3: insightface安装失败
```bash
# 需要先安装编译工具
# Ubuntu/Debian:
sudo apt-get install build-essential python3-dev

# CentOS/RHEL:
sudo yum install gcc gcc-c++ python3-devel

# Windows: 安装 Visual Studio Build Tools
```

### Q4: 模型下载慢
```bash
# 使用代理
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890

# 或手动下载后放到对应目录
```

### Q5: 内存不足
```bash
# 降低batch_size
# 使用更小的模型 (yolov8n)
# 关闭其他程序
```

## 下一步

安装完成后，请查看 [README.md](README.md) 了解如何使用系统。

快速开始：
```bash
# 1. 准备测试视频（或使用摄像头）
# 2. 修改配置文件
nano config/config.yaml

# 3. 运行演示
python demo.py --mode queue    # 排队检测
python demo.py --mode face     # 人脸识别
```
