# 快速开始 🚀

本指南帮助你在5分钟内运行人物检测和跟踪系统。

## 步骤1：安装依赖 (1分钟)

```bash
# 安装所有必需的依赖
uv pip install -e .
```

或者使用 pip：
```bash
pip install -e .
```

## 步骤2：验证安装 (30秒)

```bash
python3 verify_installation.py
```

如果看到所有 ✅，说明安装成功！

## 步骤3：准备输入视频 (1分钟)

将你的视频文件放在 `data/` 目录下：

```bash
# 创建data目录（如果不存在）
mkdir -p data

# 复制或移动你的视频到data目录
# 例如：
cp /path/to/your/video.mp4 data/demo_1min.mp4
```

## 步骤4：运行跟踪 (取决于视频长度)

### 选项A：使用默认设置（最简单）

```bash
uv run python3 person_tracking.py
```

### 选项B：使用快速运行脚本

```bash
./run_tracking.sh
```

### 选项C：自定义参数

```bash
uv run python3 person_tracking.py \
  --input data/your_video.mp4 \
  --output output/result.mp4 \
  --csv output/results.csv
```

## 步骤5：查看结果 (1分钟)

### 查看输出视频
```bash
# 使用你喜欢的视频播放器
vlc output/tracked_video.mp4
# 或
mpv output/tracked_video.mp4
# 或直接在文件管理器中打开
```

### 查看CSV结果
```bash
# 在终端查看
cat output/tracking_results.csv

# 或用Excel/LibreOffice打开
libreoffice output/tracking_results.csv
```

## 完整示例

从头到尾的完整命令序列：

```bash
# 1. 安装
uv pip install -e .

# 2. 验证
uv run python3 verify_installation.py

# 3. 准备视频（示例）
mkdir -p data
# 将你的视频放入 data/ 目录

# 4. 运行
uv run python3 person_tracking.py --input data/demo_1min.mp4

# 5. 完成！查看结果
ls -lh output/
```

## 预期输出

```
output/
├── tracked_video.mp4        # 带检测框和ID的视频
└── tracking_results.csv     # 每个人的轨迹统计
```

## 常见问题速查

### ❓ 找不到视频文件？
```bash
错误：FileNotFoundError: 输入视频文件不存在
解决：确保视频在 data/demo_1min.mp4 或使用 --input 指定正确路径
```

### ❓ 模型下载失败？
```bash
解决：首次运行会自动下载模型，请确保网络连接正常
模型大小：yolov8n.pt 约6MB
```

### ❓ 处理速度太慢？
```bash
解决：使用更快的模型
python3 person_tracking.py --model yolov8n.pt
```

### ❓ 检测不准确？
```bash
解决1：降低置信度阈值
python3 person_tracking.py --conf 0.2

解决2：使用更大的模型
python3 person_tracking.py --model yolov8m.pt
```

## 进阶技巧

### 批量处理多个视频

```bash
for video in data/*.mp4; do
  name=$(basename "$video" .mp4)
  python3 person_tracking.py \
    --input "$video" \
    --output "output/${name}_tracked.mp4" \
    --csv "output/${name}_results.csv"
done
```

### 高质量输出

```bash
python3 person_tracking.py \
  --model yolov8l.pt \
  --conf 0.4
```

### 快速测试

```bash
python3 person_tracking.py \
  --model yolov8n.pt \
  --conf 0.5
```

## 需要帮助？

- 查看 [README.md](README.md) 了解项目概述
- 查看 [USAGE_GUIDE.md](USAGE_GUIDE.md) 获取详细文档
- 查看 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 了解实现细节

## 下一步

- 尝试不同的模型和参数
- 分析CSV输出数据
- 用于你的实际场景

祝你使用愉快！🎉

