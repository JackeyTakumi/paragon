#!/bin/bash
# 配置管理快速脚本

echo "===================================="
echo "配置管理器"
echo "===================================="

# 检查配置文件
echo "📁 配置文件状态:"
for config in conf/*.yaml; do
    if [ -f "$config" ]; then
        echo "  ✅ $(basename $config)"
    else
        echo "  ❌ $(basename $config) - 不存在"
    fi
done

echo ""
echo "🎯 可用场景:"
uv run python3 scripts/config_manager.py --list-scenarios 2>/dev/null | grep -E "📋|名称:" | head -10

echo ""
echo "🤖 可用模型:"
uv run python3 scripts/config_manager.py --list-models 2>/dev/null | grep -E "📄|文件名:" | head -10

echo ""
echo "💡 使用示例:"
echo "1. 使用场景配置:"
echo "   uv run python3 person_tracking.py --scenario crowd --input data/demo_1min.mp4"
echo ""
echo "2. 使用自定义配置:"
echo "   uv run python3 person_tracking.py --config conf/default.yaml --input data/demo_1min.mp4"
echo ""
echo "3. 查看配置详情:"
echo "   uv run python3 scripts/config_manager.py --scenario crowd"
echo "   uv run python3 scripts/config_manager.py --model yolov8s"
echo "===================================="
