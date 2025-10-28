#!/usr/bin/env python3
"""
模型管理脚本
功能：下载、管理和检查YOLO模型文件
"""

import os
import sys
import argparse
from pathlib import Path
from ultralytics import YOLO

def download_model(model_name, models_dir="models"):
    """
    下载YOLO模型到指定目录
    
    Args:
        model_name: 模型名称（如yolov8n.pt）
        models_dir: 模型存储目录
    """
    try:
        # 确保models目录存在
        os.makedirs(models_dir, exist_ok=True)
        
        model_path = os.path.join(models_dir, model_name)
        
        # 如果模型已存在，询问是否重新下载
        if os.path.exists(model_path):
            print(f"模型 {model_name} 已存在: {model_path}")
            response = input("是否重新下载？(y/N): ").strip().lower()
            if response != 'y':
                print("跳过下载")
                return True
        
        print(f"正在下载模型: {model_name}")
        print("首次下载可能需要几分钟，请耐心等待...")
        
        # 下载模型（YOLO会自动处理下载）
        model = YOLO(model_name)
        
        # 将模型移动到指定目录
        if hasattr(model, 'ckpt_path') and model.ckpt_path:
            import shutil
            shutil.move(model.ckpt_path, model_path)
            print(f"模型已保存到: {model_path}")
        else:
            # 如果无法获取下载路径，尝试直接保存
            model.save(model_path)
            print(f"模型已保存到: {model_path}")
        
        return True
        
    except Exception as e:
        print(f"下载模型时发生错误: {str(e)}")
        return False

def list_models(models_dir="models"):
    """
    列出models目录中的模型文件
    
    Args:
        models_dir: 模型存储目录
    """
    if not os.path.exists(models_dir):
        print(f"模型目录不存在: {models_dir}")
        return
    
    print(f"模型目录: {os.path.abspath(models_dir)}")
    print("=" * 50)
    
    model_files = []
    for file in os.listdir(models_dir):
        if file.endswith('.pt'):
            file_path = os.path.join(models_dir, file)
            file_size = os.path.getsize(file_path)
            model_files.append((file, file_size))
    
    if not model_files:
        print("未找到任何模型文件")
        return
    
    print("已安装的模型:")
    for model_name, file_size in sorted(model_files):
        size_mb = file_size / (1024 * 1024)
        print(f"  {model_name:15s} - {size_mb:6.1f} MB")
    
    print(f"\n总计: {len(model_files)} 个模型")

def check_model(model_name, models_dir="models"):
    """
    检查模型文件是否存在
    
    Args:
        model_name: 模型名称
        models_dir: 模型存储目录
    """
    model_path = os.path.join(models_dir, model_name)
    
    if os.path.exists(model_path):
        file_size = os.path.getsize(model_path)
        size_mb = file_size / (1024 * 1024)
        print(f"✅ 模型存在: {model_path} ({size_mb:.1f} MB)")
        return True
    else:
        print(f"❌ 模型不存在: {model_path}")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='YOLO模型管理工具')
    parser.add_argument('action', choices=['download', 'list', 'check'], 
                       help='操作类型: download(下载), list(列出), check(检查)')
    parser.add_argument('--model', type=str, default='yolov8n.pt',
                       help='模型名称（用于download和check操作）')
    parser.add_argument('--models-dir', type=str, default='models',
                       help='模型存储目录')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("YOLO模型管理工具")
    print("=" * 60)
    
    if args.action == 'download':
        print(f"下载模型: {args.model}")
        print(f"存储目录: {args.models_dir}")
        print("=" * 60)
        
        success = download_model(args.model, args.models_dir)
        if success:
            print("\n✅ 模型下载完成！")
        else:
            print("\n❌ 模型下载失败！")
            sys.exit(1)
    
    elif args.action == 'list':
        print(f"列出模型目录: {args.models_dir}")
        print("=" * 60)
        list_models(args.models_dir)
    
    elif args.action == 'check':
        print(f"检查模型: {args.model}")
        print(f"模型目录: {args.models_dir}")
        print("=" * 60)
        
        exists = check_model(args.model, args.models_dir)
        if not exists:
            print(f"\n💡 提示: 使用以下命令下载模型")
            print(f"python3 scripts/model_manager.py download --model {args.model}")
            sys.exit(1)

if __name__ == "__main__":
    main()
