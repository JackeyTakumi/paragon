#!/bin/bash
# 快速运行脚本

echo "===================================="
echo "人物检测和跟踪系统 - 快速运行"
echo "===================================="

# 检查是否存在输入视频
if [ ! -f "data/demo_1min.mp4" ]; then
    echo "❌ 错误: 找不到输入视频 data/demo_1min.mp4"
    echo "请将视频文件放在 data/ 目录下"
    exit 1
fi

echo "✓ 找到输入视频: data/demo_1min.mp4"
echo ""

# 运行跟踪程序
echo "开始处理..."
python3 person_tracking.py \
    --input data/demo_1min.mp4 \
    --output output/tracked_video.mp4 \
    --csv output/tracking_results.csv \
    --model yolov8n.pt \
    --conf 0.3

echo ""
echo "===================================="
echo "处理完成！"
echo "===================================="
echo "输出文件:"
echo "  - 视频: output/tracked_video.mp4"
echo "  - CSV:  output/tracking_results.csv"
echo "===================================="
