#!/bin/bash
# 快速启动脚本 (Linux/macOS)

echo "======================================"
echo "机场监控系统 - 快速启动"
echo "======================================"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3"
    exit 1
fi

echo "Python版本: $(python3 --version)"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo ""
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
if [ ! -f "venv/.installed" ]; then
    echo ""
    echo "安装依赖..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # 检查GPU
    if command -v nvidia-smi &> /dev/null; then
        echo "检测到NVIDIA GPU，安装GPU版本..."
        pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
        pip install faiss-gpu
    else
        echo "未检测到GPU，安装CPU版本..."
        pip install torch torchvision
        pip install faiss-cpu
    fi
    
    touch venv/.installed
fi

# 检查配置
if [ ! -f "config/config.yaml" ]; then
    echo "错误: 配置文件不存在"
    exit 1
fi

# 运行演示
echo ""
echo "======================================"
echo "选择运行模式:"
echo "1. 排队检测"
echo "2. 人脸识别"
echo "3. 双模式"
echo "======================================"
read -p "请选择 (1/2/3): " choice

case $choice in
    1)
        echo "启动排队检测..."
        python demo.py --mode queue
        ;;
    2)
        echo "启动人脸识别..."
        python demo.py --mode face
        ;;
    3)
        echo "启动双模式..."
        python demo.py --mode both
        ;;
    *)
        echo "无效选择"
        exit 1
        ;;
esac

echo ""
echo "程序已退出"
