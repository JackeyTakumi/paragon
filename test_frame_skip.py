#!/usr/bin/env python3
"""
抽帧功能测试脚本
测试不同抽帧间隔的效果
"""

import subprocess
import time
import os

def test_frame_skip():
    """测试抽帧功能"""
    print("=" * 60)
    print("抽帧功能测试")
    print("=" * 60)
    
    # 测试参数
    test_cases = [
        {"frame_skip": 1, "name": "每帧检测", "expected_efficiency": 0},
        {"frame_skip": 3, "name": "3抽1", "expected_efficiency": 66.7},
        {"frame_skip": 5, "name": "5抽1", "expected_efficiency": 80},
        {"frame_skip": 10, "name": "10抽1", "expected_efficiency": 90},
    ]
    
    input_video = "data/demo_10s.mp4"
    
    if not os.path.exists(input_video):
        print(f"❌ 测试视频不存在: {input_video}")
        return
    
    print(f"📹 测试视频: {input_video}")
    print("")
    
    for i, case in enumerate(test_cases, 1):
        print(f"🧪 测试 {i}/{len(test_cases)}: {case['name']} (抽帧间隔={case['frame_skip']})")
        
        # 构建命令
        cmd = [
            "uv", "run", "python3", "person_tracking.py",
            "--input", input_video,
            "--frame-skip", str(case['frame_skip']),
            "--output", f"output/test_frame_skip_{case['frame_skip']}.mp4",
            "--csv", f"output/test_frame_skip_{case['frame_skip']}.csv"
        ]
        
        try:
            # 记录开始时间
            start_time = time.time()
            
            # 运行命令
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            # 记录结束时间
            end_time = time.time()
            duration = end_time - start_time
            
            if result.returncode == 0:
                print(f"  ✅ 成功完成 (耗时: {duration:.1f}秒)")
                
                # 从输出中提取效率信息
                output_lines = result.stdout.split('\n')
                efficiency = None
                for line in output_lines:
                    if "效率提升" in line and "%" in line:
                        try:
                            efficiency = float(line.split("效率提升: ")[1].split("%")[0])
                            break
                        except:
                            pass
                
                if efficiency is not None:
                    print(f"  📊 实际效率提升: {efficiency:.1f}%")
                    expected = case['expected_efficiency']
                    if abs(efficiency - expected) < 5:  # 允许5%误差
                        print(f"  ✅ 效率符合预期 ({expected}%)")
                    else:
                        print(f"  ⚠️  效率与预期有差异 (预期: {expected}%)")
                else:
                    print(f"  ⚠️  无法提取效率信息")
                    
            else:
                print(f"  ❌ 执行失败")
                print(f"  错误: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print(f"  ⏰ 执行超时")
        except Exception as e:
            print(f"  ❌ 执行异常: {e}")
        
        print("")
    
    print("=" * 60)
    print("✅ 抽帧功能测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_frame_skip()
