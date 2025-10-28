#!/usr/bin/env python3
"""
人物检测和跟踪脚本
使用 YOLOv8 + ByteTrack 实现视频中的人物检测和跟踪
"""

import cv2
import pandas as pd
import os
import yaml
from pathlib import Path
from ultralytics import YOLO
from collections import defaultdict
import argparse


class PersonTracker:
    """人物检测和跟踪类"""
    
    def __init__(self, model_name='yolov8n.pt', conf_threshold=0.3, iou_threshold=0.5, debug=False, 
                 track_thresh=0.5, track_buffer=30, match_thresh=0.8, frame_rate=30, config_file=None,
                 frame_skip=5):
        """
        初始化跟踪器
        
        Args:
            model_name: YOLO模型名称
            conf_threshold: 检测置信度阈值
            iou_threshold: NMS的IoU阈值
            debug: 是否显示调试信息
            track_thresh: ByteTrack跟踪阈值
            track_buffer: ByteTrack跟踪缓冲区大小
            match_thresh: ByteTrack匹配阈值
            frame_rate: 视频帧率
            config_file: 配置文件路径
            frame_skip: 抽帧间隔（5表示5抽1，即每5帧检测1次）
        """
        # 加载配置文件（如果提供）
        if config_file and os.path.exists(config_file):
            self._load_config(config_file)
        else:
            self.config = {}
        # 检查模型文件路径
        model_path = model_name
        if not os.path.exists(model_name):
            # 尝试在models目录中查找
            models_dir = "models"
            if os.path.exists(os.path.join(models_dir, model_name)):
                model_path = os.path.join(models_dir, model_name)
            else:
                print(f"警告: 模型文件 {model_name} 不存在，将尝试从网络下载")
        
        print(f"正在加载模型: {model_path}")
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.debug = debug
        
        # ByteTrack参数
        self.track_thresh = track_thresh
        self.track_buffer = track_buffer
        self.match_thresh = match_thresh
        self.frame_rate = frame_rate
        
        # 抽帧参数
        self.frame_skip = frame_skip
        self.detection_frame_count = 0  # 检测帧计数器
        
        # 存储ByteTrack参数（暂时不使用自定义配置）
        # self._create_bytetrack_config()
        
        # 跟踪数据：记录每个track_id的出现帧
        self.track_data = defaultdict(list)
        
        # 检测统计信息
        self.detection_stats = {
            'total_detections': 0,
            'high_conf_detections': 0,  # 置信度 > 0.7
            'medium_conf_detections': 0,  # 置信度 0.3-0.7
            'low_conf_detections': 0,   # 置信度 < 0.3
            'frames_with_detections': 0,
            'frames_without_detections': 0,
            'confidence_scores': [],
            'total_frames_processed': 0,
            'detection_frames': 0,
            'frame_skip': frame_skip
        }
    
    def _create_bytetrack_config(self):
        """创建ByteTrack配置文件"""
        config_content = f"""# ByteTrack配置文件
# 自动生成，请勿手动修改

# 跟踪器类型
tracker_type: bytetrack

# ByteTrack核心参数
track_thresh: {self.track_thresh}
track_buffer: {self.track_buffer}
match_thresh: {self.match_thresh}
frame_rate: {self.frame_rate}

# 其他ByteTrack参数
proximity_thresh: 0.5
appearance_thresh: 0.25
new_track_thresh: 0.6
high_thresh: 0.6
low_thresh: 0.1
"""
        
        config_path = "bytetrack_custom.yaml"
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        self.bytetrack_config = config_path
    
    def _load_config(self, config_file):
        """加载配置文件"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            print(f"✅ 已加载配置文件: {config_file}")
        except Exception as e:
            print(f"❌ 加载配置文件失败: {e}")
            self.config = {}
    
    def _get_config_value(self, key_path, default_value):
        """
        从配置中获取值
        
        Args:
            key_path: 配置键路径，如 'model.conf_threshold'
            default_value: 默认值
            
        Returns:
            配置值或默认值
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default_value
        
        return value
        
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
                
                # 抽帧检测逻辑
                should_detect = (frame_idx % self.frame_skip == 1) or (self.frame_skip == 1)
                
                if should_detect:
                    # 使用YOLO进行检测和跟踪
                    # persist=True 启用跟踪，tracker选择ByteTrack
                    results = self.model.track(
                        frame, 
                        persist=True, 
                        conf=self.conf_threshold,
                        iou=self.iou_threshold,  # NMS的IoU阈值
                        classes=[0],  # 只检测人（class 0）
                        tracker="bytetrack.yaml",  # 使用默认ByteTrack配置
                        verbose=False
                    )
                    self.detection_frame_count += 1
                else:
                    # 非检测帧，使用上一帧的跟踪结果进行预测
                    # 这里可以添加简单的运动预测逻辑
                    results = [type('obj', (object,), {
                        'boxes': None,
                        'id': None
                    })()]
                
                # 更新总帧数统计
                self.detection_stats['total_frames_processed'] += 1
                
                # 统计检测信息
                if should_detect:
                    self.detection_stats['detection_frames'] += 1
                    
                if results[0].boxes is not None:
                    boxes = results[0].boxes.xyxy.cpu().numpy()
                    confidences = results[0].boxes.conf.cpu().numpy()
                    track_ids = results[0].boxes.id.cpu().numpy().astype(int) if results[0].boxes.id is not None else None
                    
                    # 更新统计信息
                    self.detection_stats['frames_with_detections'] += 1
                    self.detection_stats['total_detections'] += len(boxes)
                    
                    for conf in confidences:
                        self.detection_stats['confidence_scores'].append(conf)
                        if conf > 0.7:
                            self.detection_stats['high_conf_detections'] += 1
                        elif conf > 0.3:
                            self.detection_stats['medium_conf_detections'] += 1
                        else:
                            self.detection_stats['low_conf_detections'] += 1
                    
                    # 打印检测信息用于调试
                    if self.debug:
                        detection_type = "检测帧" if should_detect else "跟踪帧"
                        print(f"\n帧 {frame_idx} ({detection_type}): 检测到 {len(boxes)} 个目标")
                        for i, (box, conf) in enumerate(zip(boxes, confidences)):
                            x1, y1, x2, y2 = map(int, box)
                            track_id = track_ids[i] if track_ids is not None else "N/A"
                            print(f"  目标 {i+1}: 置信度={conf:.3f}, 位置=({x1},{y1},{x2},{y2}), ID={track_id}")
                else:
                    self.detection_stats['frames_without_detections'] += 1
                    if self.debug:
                        detection_type = "检测帧" if should_detect else "跟踪帧"
                        print(f"\n帧 {frame_idx} ({detection_type}): 未检测到任何目标")
                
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
            
            # 清理临时配置文件（如果存在）
            # if hasattr(self, 'bytetrack_config') and os.path.exists(self.bytetrack_config):
            #     try:
            #         os.remove(self.bytetrack_config)
            #     except:
            #         pass  # 忽略删除错误
        
        # 生成CSV文件
        self._generate_csv(output_csv, fps)
        
        # 打印检测统计信息
        self._print_detection_stats()
    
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
    
    def _print_detection_stats(self):
        """打印检测统计信息"""
        stats = self.detection_stats
        
        print("\n" + "=" * 60)
        print("🔍 检测精度分析报告")
        print("=" * 60)
        
        total_frames = stats['frames_with_detections'] + stats['frames_without_detections']
        detection_rate = (stats['frames_with_detections'] / total_frames * 100) if total_frames > 0 else 0
        
        print(f"📊 总体统计:")
        print(f"  总帧数: {total_frames}")
        print(f"  有检测的帧数: {stats['frames_with_detections']} ({detection_rate:.1f}%)")
        print(f"  无检测的帧数: {stats['frames_without_detections']} ({100-detection_rate:.1f}%)")
        print(f"  总检测次数: {stats['total_detections']}")
        
        # 抽帧统计
        frame_skip = stats.get('frame_skip', 1)
        detection_frames = stats.get('detection_frames', 0)
        total_processed = stats.get('total_frames_processed', 0)
        
        print(f"\n⚡ 抽帧统计:")
        print(f"  抽帧间隔: {frame_skip} (每{frame_skip}帧检测1次)")
        print(f"  实际检测帧数: {detection_frames}")
        print(f"  处理总帧数: {total_processed}")
        if detection_frames > 0:
            efficiency = (1 - detection_frames / total_processed) * 100 if total_processed > 0 else 0
            print(f"  效率提升: {efficiency:.1f}%")
        
        if stats['total_detections'] > 0:
            avg_detections_per_frame = stats['total_detections'] / stats['frames_with_detections']
            print(f"  平均每帧检测数: {avg_detections_per_frame:.2f}")
        
        print(f"\n🎯 置信度分布:")
        print(f"  高置信度 (>0.7): {stats['high_conf_detections']} ({stats['high_conf_detections']/stats['total_detections']*100:.1f}%)" if stats['total_detections'] > 0 else "  高置信度 (>0.7): 0 (0.0%)")
        print(f"  中置信度 (0.3-0.7): {stats['medium_conf_detections']} ({stats['medium_conf_detections']/stats['total_detections']*100:.1f}%)" if stats['total_detections'] > 0 else "  中置信度 (0.3-0.7): 0 (0.0%)")
        print(f"  低置信度 (<0.3): {stats['low_conf_detections']} ({stats['low_conf_detections']/stats['total_detections']*100:.1f}%)" if stats['total_detections'] > 0 else "  低置信度 (<0.3): 0 (0.0%)")
        
        if stats['confidence_scores']:
            import numpy as np
            conf_scores = np.array(stats['confidence_scores'])
            print(f"\n📈 置信度统计:")
            print(f"  平均置信度: {np.mean(conf_scores):.3f}")
            print(f"  中位数置信度: {np.median(conf_scores):.3f}")
            print(f"  最高置信度: {np.max(conf_scores):.3f}")
            print(f"  最低置信度: {np.min(conf_scores):.3f}")
            print(f"  标准差: {np.std(conf_scores):.3f}")
        
        print(f"\n💡 精度诊断建议:")
        if detection_rate < 50:
            print("  ⚠️  检测率较低，建议:")
            print("     - 降低置信度阈值 (--conf 0.2)")
            print("     - 使用更大的模型 (--model yolov8s.pt)")
        elif stats['high_conf_detections'] / stats['total_detections'] < 0.3 if stats['total_detections'] > 0 else True:
            print("  ⚠️  高置信度检测较少，建议:")
            print("     - 提高置信度阈值 (--conf 0.5)")
            print("     - 使用更大的模型 (--model yolov8m.pt)")
        else:
            print("  ✅ 检测质量良好！")
        
        print("=" * 60)
    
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


def list_available_models():
    """列出models目录中可用的模型文件"""
    models_dir = "models"
    
    print("=" * 60)
    print("📁 可用模型文件")
    print("=" * 60)
    
    if not os.path.exists(models_dir):
        print(f"❌ 模型目录不存在: {models_dir}")
        print("💡 提示: 使用以下命令创建目录并下载模型")
        print("   mkdir -p models")
        print("   uv run python3 scripts/model_manager.py download --model yolov8n.pt")
        return
    
    model_files = []
    for file in os.listdir(models_dir):
        if file.endswith('.pt'):
            file_path = os.path.join(models_dir, file)
            file_size = os.path.getsize(file_path)
            model_files.append((file, file_size))
    
    if not model_files:
        print(f"❌ 模型目录为空: {os.path.abspath(models_dir)}")
        print("💡 提示: 使用以下命令下载模型")
        print("   uv run python3 scripts/model_manager.py download --model yolov8n.pt")
        return
    
    print(f"模型目录: {os.path.abspath(models_dir)}")
    print("")
    print("已安装的模型:")
    
    for model_name, file_size in sorted(model_files):
        size_mb = file_size / (1024 * 1024)
        print(f"  📄 {model_name:15s} - {size_mb:6.1f} MB")
    
    print(f"\n总计: {len(model_files)} 个模型")
    print("")
    print("💡 使用方法:")
    print("   uv run python3 person_tracking.py --model yolov8n.pt --input data/demo_1min.mp4")
    print("=" * 60)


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
        default='yolov8l.pt',
        help='YOLO模型文件名（优先从models/目录加载，如yolov8n.pt, yolov8s.pt等）'
    )
    parser.add_argument(
        '--list-models', 
        action='store_true',
        help='列出models目录中可用的模型文件'
    )
    parser.add_argument(
        '--conf', 
        type=float, 
        default=0.3,
        help='检测置信度阈值'
    )
    parser.add_argument(
        '--iou', 
        type=float, 
        default=0.5,
        help='NMS的IoU阈值（用于去除重复检测框）'
    )
    parser.add_argument(
        '--debug', 
        action='store_true',
        help='显示检测调试信息'
    )
    parser.add_argument(
        '--track-thresh', 
        type=float, 
        default=0.5,
        help='ByteTrack跟踪阈值（0.1-1.0，默认0.5）'
    )
    parser.add_argument(
        '--track-buffer', 
        type=int, 
        default=30,
        help='ByteTrack跟踪缓冲区大小（10-100，默认30）'
    )
    parser.add_argument(
        '--match-thresh', 
        type=float, 
        default=0.8,
        help='ByteTrack匹配阈值（0.1-1.0，默认0.8）'
    )
    parser.add_argument(
        '--frame-rate', 
        type=int, 
        default=30,
        help='视频帧率（10-60，默认30）'
    )
    parser.add_argument(
        '--config', 
        type=str, 
        help='配置文件路径（如conf/default.yaml）'
    )
    parser.add_argument(
        '--scenario', 
        type=str, 
        help='场景配置名称（如crowd, sparse, fast_motion等）'
    )
    parser.add_argument(
        '--frame-skip', 
        type=int, 
        default=5,
        help='抽帧间隔（5表示5抽1，即每5帧检测1次，1表示每帧都检测）'
    )
    
    args = parser.parse_args()
    
    # 如果用户要求列出模型，则列出并退出
    if args.list_models:
        list_available_models()
        return
    
    # 处理配置文件
    config_file = None
    if args.config:
        config_file = args.config
    elif args.scenario:
        # 加载场景配置
        scenario_config_path = f"conf/scenarios.yaml"
        if os.path.exists(scenario_config_path):
            with open(scenario_config_path, 'r', encoding='utf-8') as f:
                scenarios = yaml.safe_load(f)
            if args.scenario in scenarios:
                scenario_config = scenarios[args.scenario]
                print(f"🎯 使用场景配置: {scenario_config.get('name', args.scenario)}")
                print(f"📝 描述: {scenario_config.get('description', 'N/A')}")
                
                # 应用场景配置
                if 'model' in scenario_config:
                    args.model = scenario_config['model']
                if 'conf_threshold' in scenario_config:
                    args.conf = scenario_config['conf_threshold']
                if 'iou_threshold' in scenario_config:
                    args.iou = scenario_config['iou_threshold']
                if 'frame_skip' in scenario_config:
                    args.frame_skip = scenario_config['frame_skip']
                    
                if 'bytetrack' in scenario_config:
                    bytetrack_config = scenario_config['bytetrack']
                    if 'track_thresh' in bytetrack_config:
                        args.track_thresh = bytetrack_config['track_thresh']
                    if 'track_buffer' in bytetrack_config:
                        args.track_buffer = bytetrack_config['track_buffer']
                    if 'match_thresh' in bytetrack_config:
                        args.match_thresh = bytetrack_config['match_thresh']
                    if 'frame_rate' in bytetrack_config:
                        args.frame_rate = bytetrack_config['frame_rate']
            else:
                print(f"❌ 场景 '{args.scenario}' 不存在")
                print("可用场景: crowd, sparse, fast_motion, occlusion, realtime, high_accuracy")
                return
        else:
            print(f"❌ 场景配置文件不存在: {scenario_config_path}")
            return
    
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
    print(f"NMS IoU阈值: {args.iou}")
    print(f"调试模式: {'开启' if args.debug else '关闭'}")
    print(f"ByteTrack参数:")
    print(f"  跟踪阈值: {args.track_thresh}")
    print(f"  跟踪缓冲区: {args.track_buffer}")
    print(f"  匹配阈值: {args.match_thresh}")
    print(f"  帧率: {args.frame_rate}")
    print("注意: ByteTrack参数已接收，但当前使用默认配置")
    print(f"抽帧设置:")
    print(f"  抽帧间隔: {args.frame_skip} (每{args.frame_skip}帧检测1次)")
    print(f"  效率提升: 约{100 - (100/args.frame_skip):.1f}%")
    print("=" * 60)
    
    # 创建跟踪器并处理视频
    tracker = PersonTracker(
        model_name=args.model, 
        conf_threshold=args.conf, 
        iou_threshold=args.iou, 
        debug=args.debug,
        track_thresh=args.track_thresh,
        track_buffer=args.track_buffer,
        match_thresh=args.match_thresh,
        frame_rate=args.frame_rate,
        config_file=config_file,
        frame_skip=args.frame_skip
    )
    tracker.process_video(args.input, args.output, args.csv)
    
    print("\n" + "=" * 60)
    print("✅ 处理完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()

