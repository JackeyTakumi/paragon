#!/usr/bin/env python3
"""
人物检测和跟踪脚本
使用 YOLOv8 + ByteTrack 实现视频中的人物检测和跟踪
"""

import cv2
import pandas as pd
from pathlib import Path
from ultralytics import YOLO
from collections import defaultdict
import argparse


class PersonTracker:
    """人物检测和跟踪类"""
    
    def __init__(self, model_name='yolov8n.pt', conf_threshold=0.3):
        """
        初始化跟踪器
        
        Args:
            model_name: YOLO模型名称
            conf_threshold: 检测置信度阈值
        """
        print(f"正在加载模型: {model_name}")
        self.model = YOLO(model_name)
        self.conf_threshold = conf_threshold
        
        # 跟踪数据：记录每个track_id的出现帧
        self.track_data = defaultdict(list)
        
    def process_video(self, input_video, output_video, output_csv):
        """
        处理视频，进行人物检测和跟踪
        
        Args:
            input_video: 输入视频路径
            output_video: 输出视频路径
            output_csv: 输出CSV路径
        """
        # 检查输入文件
        if not Path(input_video).exists():
            raise FileNotFoundError(f"输入视频文件不存在: {input_video}")
        
        print(f"\n开始处理视频: {input_video}")
        
        # 打开视频
        cap = cv2.VideoCapture(input_video)
        
        # 获取视频属性
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"视频信息:")
        print(f"  分辨率: {width}x{height}")
        print(f"  帧率: {fps} FPS")
        print(f"  总帧数: {total_frames}")
        
        # 创建视频写入器
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
        
        frame_idx = 0
        
        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_idx += 1
                
                # 使用YOLO进行检测和跟踪
                # persist=True 启用跟踪，tracker选择ByteTrack
                results = self.model.track(
                    frame, 
                    persist=True, 
                    conf=self.conf_threshold,
                    classes=[0],  # 只检测人（class 0）
                    tracker="bytetrack.yaml",
                    verbose=False
                )
                
                # 处理检测结果
                if results[0].boxes is not None and results[0].boxes.id is not None:
                    boxes = results[0].boxes.xyxy.cpu().numpy()  # 边界框坐标
                    track_ids = results[0].boxes.id.cpu().numpy().astype(int)  # 跟踪ID
                    confidences = results[0].boxes.conf.cpu().numpy()  # 置信度
                    
                    # 绘制每个检测框
                    for box, track_id, conf in zip(boxes, track_ids, confidences):
                        x1, y1, x2, y2 = map(int, box)
                        
                        # 记录这个track_id在这一帧出现
                        self.track_data[track_id].append(frame_idx)
                        
                        # 绘制边界框（绿色）
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        
                        # 在框的右上角显示track_id
                        label = f"ID: {track_id}"
                        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                        
                        # 绘制文本背景
                        cv2.rectangle(
                            frame, 
                            (x2 - label_size[0] - 10, y1 - label_size[1] - 10),
                            (x2, y1),
                            (0, 255, 0),
                            -1
                        )
                        
                        # 绘制文本
                        cv2.putText(
                            frame, 
                            label, 
                            (x2 - label_size[0] - 5, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 0, 0),
                            2
                        )
                
                # 写入处理后的帧
                out.write(frame)
                
                # 显示进度
                if frame_idx % 30 == 0:
                    progress = (frame_idx / total_frames) * 100
                    print(f"\r处理进度: {frame_idx}/{total_frames} ({progress:.1f}%)", end='')
        
        finally:
            # 释放资源
            cap.release()
            out.release()
            print(f"\n\n视频处理完成！")
            print(f"输出视频: {output_video}")
        
        # 生成CSV文件
        self._generate_csv(output_csv, fps)
    
    def _generate_csv(self, output_csv, fps):
        """
        生成CSV文件，记录每个人的trace_id和存在时间
        
        Args:
            output_csv: 输出CSV文件路径
            fps: 视频帧率
        """
        print(f"\n正在生成CSV文件...")
        
        # 准备数据
        data = []
        for track_id, frames in sorted(self.track_data.items()):
            # 计算时间范围
            first_frame = min(frames)
            last_frame = max(frames)
            
            # 转换为时间（秒）
            start_time = first_frame / fps
            end_time = last_frame / fps
            duration = end_time - start_time
            
            # 格式化时间字符串
            start_time_str = self._format_time(start_time)
            end_time_str = self._format_time(end_time)
            duration_str = self._format_time(duration)
            
            data.append({
                'trace_id': track_id,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'duration': duration_str,
                'start_frame': first_frame,
                'end_frame': last_frame,
                'total_frames': len(frames)
            })
        
        # 创建DataFrame并保存
        df = pd.DataFrame(data)
        df.to_csv(output_csv, index=False)
        
        print(f"CSV文件已生成: {output_csv}")
        print(f"检测到 {len(data)} 个不同的人物轨迹")
        
        # 打印统计信息
        if len(data) > 0:
            print("\n轨迹统计:")
            print(df.to_string(index=False))
    
    @staticmethod
    def _format_time(seconds):
        """
        将秒数格式化为 HH:MM:SS.mmm 格式
        
        Args:
            seconds: 秒数
            
        Returns:
            格式化的时间字符串
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='人物检测和跟踪')
    parser.add_argument(
        '--input', 
        type=str, 
        default='data/demo_1min.mp4',
        help='输入视频路径'
    )
    parser.add_argument(
        '--output', 
        type=str, 
        default='output/tracked_video.mp4',
        help='输出视频路径'
    )
    parser.add_argument(
        '--csv', 
        type=str, 
        default='output/tracking_results.csv',
        help='输出CSV文件路径'
    )
    parser.add_argument(
        '--model', 
        type=str, 
        default='yolov8n.pt',
        help='YOLO模型（yolov8n.pt, yolov8s.pt, yolov8m.pt等）'
    )
    parser.add_argument(
        '--conf', 
        type=float, 
        default=0.3,
        help='检测置信度阈值'
    )
    
    args = parser.parse_args()
    
    # 创建输出目录
    output_dir = Path(args.output).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    csv_dir = Path(args.csv).parent
    csv_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("人物检测和跟踪系统")
    print("模型: YOLOv8 + ByteTrack")
    print("=" * 60)
    print(f"输入视频: {args.input}")
    print(f"输出视频: {args.output}")
    print(f"输出CSV: {args.csv}")
    print(f"使用模型: {args.model}")
    print(f"置信度阈值: {args.conf}")
    print("=" * 60)
    
    # 创建跟踪器并处理视频
    tracker = PersonTracker(model_name=args.model, conf_threshold=args.conf)
    tracker.process_video(args.input, args.output, args.csv)
    
    print("\n" + "=" * 60)
    print("✅ 处理完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
