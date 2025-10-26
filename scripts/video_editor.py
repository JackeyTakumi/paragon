#!/usr/bin/env python3
"""
视频剪辑脚本
功能：将demo.mp4剪辑为只保留前1分钟的内容，输出为demo1.mp4
"""

from moviepy import VideoFileClip
import os
import sys

def trim_video(input_file, output_file, duration_minutes=1):
    """
    剪辑视频文件，只保留指定时长的内容
    
    Args:
        input_file (str): 输入视频文件路径
        output_file (str): 输出视频文件路径
        duration_minutes (int): 保留的时长（分钟）
    """
    try:
        # 检查输入文件是否存在
        if not os.path.exists(input_file):
            print(f"错误：输入文件 {input_file} 不存在")
            return False
        
        print(f"开始处理视频文件：{input_file}")
        
        # 加载视频文件
        video = VideoFileClip(input_file)
        
        # 获取视频总时长
        total_duration = video.duration
        print(f"视频总时长：{total_duration:.2f} 秒")
        
        # 计算要保留的时长（秒）
        duration_seconds = duration_minutes * 60
        
        # 如果视频时长小于指定时长，则保留整个视频
        if total_duration <= duration_seconds:
            print(f"视频时长小于 {duration_minutes} 分钟，将保留整个视频")
            trimmed_video = video
        else:
            print(f"剪辑视频，保留前 {duration_minutes} 分钟")
            # 剪辑视频，只保留前1分钟
            trimmed_video = video.subclipped(0, duration_seconds)
        
        # 输出剪辑后的视频
        print(f"正在输出到：{output_file}")
        trimmed_video.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        # 关闭视频对象以释放内存
        video.close()
        trimmed_video.close()
        
        print(f"视频剪辑完成！输出文件：{output_file}")
        return True
        
    except Exception as e:
        print(f"处理视频时发生错误：{str(e)}")
        return False

def main():
    """主函数"""
    input_file = "demo.mp4"
    output_file = "demo1.mp4"
    duration_minutes = 1
    
    print("=" * 50)
    print("视频剪辑工具")
    print("=" * 50)
    print(f"输入文件：{input_file}")
    print(f"输出文件：{output_file}")
    print(f"保留时长：{duration_minutes} 分钟")
    print("=" * 50)
    
    # 执行视频剪辑
    success = trim_video(input_file, output_file, duration_minutes)
    
    if success:
        print("\n✅ 视频剪辑成功完成！")
        # 检查输出文件是否存在
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"输出文件大小：{file_size / (1024*1024):.2f} MB")
    else:
        print("\n❌ 视频剪辑失败！")
        sys.exit(1)

if __name__ == "__main__":
    main()
