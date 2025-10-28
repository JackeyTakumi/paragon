#!/usr/bin/env python3
"""
安装验证脚本
检查所有必需的依赖是否正确安装
"""

import sys

def check_module(module_name, package_name=None):
    """检查模块是否可以导入"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✅ {package_name:20s} - 已安装")
        return True
    except ImportError:
        print(f"❌ {package_name:20s} - 未安装")
        return False

def main():
    print("=" * 60)
    print("人物检测与跟踪系统 - 依赖检查")
    print("=" * 60)
    print()
    
    modules = [
        ("cv2", "opencv-python"),
        ("pandas", "pandas"),
        ("numpy", "numpy"),
        ("ultralytics", "ultralytics"),
    ]
    
    all_installed = True
    
    for module, package in modules:
        if not check_module(module, package):
            all_installed = False
    
    print()
    print("=" * 60)
    
    if all_installed:
        print("✅ 所有依赖已正确安装！")
        print()
        print("你可以开始使用系统了：")
        print("  python3 person_tracking.py --input data/demo_1min.mp4")
        print("  或")
        print("  ./run_tracking.sh")
        print("=" * 60)
        return 0
    else:
        print("❌ 某些依赖未安装！")
        print()
        print("请运行以下命令安装依赖：")
        print("  uv pip install -e .")
        print("  或")
        print("  pip install -e .")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())

