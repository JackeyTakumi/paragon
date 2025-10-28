#!/usr/bin/env python3
"""
配置管理器
用于读取和管理项目配置文件
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理器类"""
    
    def __init__(self, conf_dir: str = "conf"):
        """
        初始化配置管理器
        
        Args:
            conf_dir: 配置文件目录
        """
        self.conf_dir = Path(conf_dir)
        self.configs = {}
        self._load_all_configs()
    
    def _load_all_configs(self):
        """加载所有配置文件"""
        config_files = {
            'default': 'default.yaml',
            'bytetrack': 'bytetrack.yaml',
            'models': 'models.yaml',
            'scenarios': 'scenarios.yaml',
            'paths': 'paths.yaml',
            'debug': 'debug.yaml'
        }
        
        for name, filename in config_files.items():
            config_path = self.conf_dir / filename
            if config_path.exists():
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        self.configs[name] = yaml.safe_load(f)
                except Exception as e:
                    print(f"警告: 无法加载配置文件 {config_path}: {e}")
                    self.configs[name] = {}
            else:
                print(f"警告: 配置文件不存在: {config_path}")
                self.configs[name] = {}
    
    def get_config(self, config_name: str) -> Dict[str, Any]:
        """
        获取指定配置
        
        Args:
            config_name: 配置名称
            
        Returns:
            配置字典
        """
        return self.configs.get(config_name, {})
    
    def get_scenario_config(self, scenario_name: str) -> Dict[str, Any]:
        """
        获取场景配置
        
        Args:
            scenario_name: 场景名称
            
        Returns:
            场景配置字典
        """
        scenarios = self.get_config('scenarios')
        return scenarios.get(scenario_name, {})
    
    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        """
        获取模型配置
        
        Args:
            model_name: 模型名称
            
        Returns:
            模型配置字典
        """
        models = self.get_config('models')
        available_models = models.get('available_models', {})
        return available_models.get(model_name, {})
    
    def get_path(self, path_type: str, path_name: str) -> str:
        """
        获取路径配置
        
        Args:
            path_type: 路径类型 (input, output, config, scripts, docs, temp)
            path_name: 路径名称
            
        Returns:
            路径字符串
        """
        paths = self.get_config('paths')
        path_config = paths.get(path_type, {})
        return path_config.get(path_name, '')
    
    def list_scenarios(self) -> Dict[str, Dict[str, Any]]:
        """
        列出所有可用场景
        
        Returns:
            场景配置字典
        """
        scenarios = self.get_config('scenarios')
        return {k: v for k, v in scenarios.items() if isinstance(v, dict) and 'name' in v}
    
    def list_models(self) -> Dict[str, Dict[str, Any]]:
        """
        列出所有可用模型
        
        Returns:
            模型配置字典
        """
        models = self.get_config('models')
        available_models = models.get('available_models', {})
        return available_models
    
    def get_default_config(self) -> Dict[str, Any]:
        """
        获取默认配置
        
        Returns:
            默认配置字典
        """
        return self.get_config('default')
    
    def print_config_summary(self):
        """打印配置摘要"""
        print("=" * 60)
        print("📁 配置管理器状态")
        print("=" * 60)
        
        # 基本配置
        default_config = self.get_default_config()
        print(f"📄 默认配置: {len(default_config)} 项")
        
        # 模型配置
        models = self.list_models()
        print(f"🤖 可用模型: {len(models)} 个")
        
        # 场景配置
        scenarios = self.list_scenarios()
        print(f"🎯 可用场景: {len(scenarios)} 个")
        
        # 路径配置
        paths = self.get_config('paths')
        print(f"📂 路径配置: {len(paths)} 类")
        
        print("=" * 60)
    
    def print_scenarios(self):
        """打印所有可用场景"""
        scenarios = self.list_scenarios()
        
        print("=" * 60)
        print("🎯 可用场景配置")
        print("=" * 60)
        
        for name, config in scenarios.items():
            print(f"\n📋 {name.upper()}")
            print(f"  名称: {config.get('name', 'N/A')}")
            print(f"  描述: {config.get('description', 'N/A')}")
            print(f"  模型: {config.get('model', 'N/A')}")
            print(f"  置信度: {config.get('conf_threshold', 'N/A')}")
            print(f"  IoU阈值: {config.get('iou_threshold', 'N/A')}")
        
        print("=" * 60)
    
    def print_models(self):
        """打印所有可用模型"""
        models = self.list_models()
        
        print("=" * 60)
        print("🤖 可用模型配置")
        print("=" * 60)
        
        for name, config in models.items():
            print(f"\n📄 {name.upper()}")
            print(f"  文件名: {config.get('name', 'N/A')}")
            print(f"  大小: {config.get('size', 'N/A')}")
            print(f"  速度: {config.get('speed', 'N/A')}")
            print(f"  精度: {config.get('accuracy', 'N/A')}")
            print(f"  描述: {config.get('description', 'N/A')}")
        
        print("=" * 60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='配置管理器')
    parser.add_argument('--list-scenarios', action='store_true', help='列出所有场景配置')
    parser.add_argument('--list-models', action='store_true', help='列出所有模型配置')
    parser.add_argument('--summary', action='store_true', help='显示配置摘要')
    parser.add_argument('--scenario', type=str, help='显示指定场景配置')
    parser.add_argument('--model', type=str, help='显示指定模型配置')
    
    args = parser.parse_args()
    
    # 创建配置管理器
    config_manager = ConfigManager()
    
    if args.list_scenarios:
        config_manager.print_scenarios()
    elif args.list_models:
        config_manager.print_models()
    elif args.summary:
        config_manager.print_config_summary()
    elif args.scenario:
        scenario_config = config_manager.get_scenario_config(args.scenario)
        if scenario_config:
            print(f"场景配置 '{args.scenario}':")
            print(yaml.dump(scenario_config, default_flow_style=False))
        else:
            print(f"场景 '{args.scenario}' 不存在")
    elif args.model:
        model_config = config_manager.get_model_config(args.model)
        if model_config:
            print(f"模型配置 '{args.model}':")
            print(yaml.dump(model_config, default_flow_style=False))
        else:
            print(f"模型 '{args.model}' 不存在")
    else:
        config_manager.print_config_summary()


if __name__ == "__main__":
    main()
