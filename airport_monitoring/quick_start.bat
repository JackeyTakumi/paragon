@echo off
REM 快速启动脚本 (Windows)

echo ======================================
echo 机场监控系统 - 快速启动
echo ======================================

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python
    pause
    exit /b 1
)

echo Python版本:
python --version

REM 检查虚拟环境
if not exist "venv" (
    echo.
    echo 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
if not exist "venv\.installed" (
    echo.
    echo 安装依赖...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    
    REM 检查GPU (简化检查)
    nvidia-smi >nul 2>&1
    if errorlevel 0 (
        echo 检测到NVIDIA GPU，安装GPU版本...
        pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
        pip install faiss-gpu
    ) else (
        echo 未检测到GPU，安装CPU版本...
        pip install torch torchvision
        pip install faiss-cpu
    )
    
    type nul > venv\.installed
)

REM 检查配置
if not exist "config\config.yaml" (
    echo 错误: 配置文件不存在
    pause
    exit /b 1
)

REM 运行演示
echo.
echo ======================================
echo 选择运行模式:
echo 1. 排队检测
echo 2. 人脸识别
echo 3. 双模式
echo ======================================
set /p choice=请选择 (1/2/3): 

if "%choice%"=="1" (
    echo 启动排队检测...
    python demo.py --mode queue
) else if "%choice%"=="2" (
    echo 启动人脸识别...
    python demo.py --mode face
) else if "%choice%"=="3" (
    echo 启动双模式...
    python demo.py --mode both
) else (
    echo 无效选择
    pause
    exit /b 1
)

echo.
echo 程序已退出
pause
