"""
演示脚本 - 同时运行排队检测和人脸识别
"""

import cv2
import yaml
import numpy as np
from pathlib import Path
import time
import argparse


def load_config(config_path: str = 'config/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def demo_queue_detection(config: dict):
    """排队检测演示"""
    print("\n" + "="*60)
    print("排队检测演示")
    print("="*60)
    
    try:
        from queue_detection.detector import QueueDetector
    except ImportError:
        print("错误: 无法导入排队检测模块")
        print("请确保已安装: pip install ultralytics")
        return
    
    queue_config = config['queue_detection']
    
    # 检查视频源
    video_source = queue_config['video_source']
    if isinstance(video_source, str) and not video_source.isdigit():
        if not Path(video_source).exists():
            print(f"警告: 视频文件不存在: {video_source}")
            print("请将测试视频放到 data/videos/ 目录，或使用摄像头（设置为 0, 1 等）")
            return
    
    print(f"视频源: {video_source}")
    print(f"告警阈值: {queue_config['alert']['duration_threshold']}秒")
    print("\n快捷键:")
    print("  q - 退出")
    print("\n正在初始化...")
    
    # 初始化检测器
    detector = QueueDetector(queue_config)
    
    # 打开视频
    cap = cv2.VideoCapture(video_source if isinstance(video_source, str) and video_source.isdigit() 
                          else str(video_source))
    
    if not cap.isOpened():
        print(f"错误: 无法打开视频源")
        return
    
    print("开始处理...\n")
    
    fps_list = []
    frame_count = 0
    
    while True:
        start_time = time.time()
        
        ret, frame = cap.read()
        if not ret:
            print("视频结束或读取失败")
            break
        
        frame_count += 1
        
        # 检测
        tracks, queue_info, alerts = detector.detect(frame)
        
        # 可视化
        vis_frame = detector.visualize(frame, tracks, queue_info, alerts)
        
        # 计算FPS
        elapsed = time.time() - start_time
        fps = 1.0 / elapsed if elapsed > 0 else 0
        fps_list.append(fps)
        
        # 显示FPS
        avg_fps = np.mean(fps_list[-30:])  # 最近30帧的平均FPS
        cv2.putText(vis_frame, f"FPS: {avg_fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # 显示
        cv2.imshow('Queue Detection Demo', vis_frame)
        
        # 打印告警
        if alerts:
            for alert in alerts:
                print(f"⚠️  {alert['message']}")
        
        # 每30帧打印一次统计
        if frame_count % 30 == 0:
            print(f"帧 {frame_count}: 追踪 {len(tracks)} 人, 排队 {len(queue_info)} 人, FPS {avg_fps:.1f}")
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n处理完成:")
    print(f"  总帧数: {frame_count}")
    print(f"  平均FPS: {np.mean(fps_list):.1f}")


def demo_face_recognition(config: dict):
    """人脸识别演示"""
    print("\n" + "="*60)
    print("人脸识别演示")
    print("="*60)
    
    try:
        from face_recognition.recognizer import FaceRecognizer
    except ImportError:
        print("错误: 无法导入人脸识别模块")
        print("请确保已安装: pip install insightface faiss-cpu")
        return
    
    face_config = config['face_recognition']
    
    # 检查视频源
    video_source = face_config['video_source']
    if isinstance(video_source, str) and not video_source.isdigit():
        if not Path(video_source).exists():
            print(f"警告: 视频文件不存在: {video_source}")
            print("请将测试视频放到 data/videos/ 目录，或使用摄像头（设置为 0, 1 等）")
            return
    
    print(f"视频源: {video_source}")
    print(f"抓拍间隔: {face_config['capture']['capture_interval']}秒")
    print(f"相似度阈值: {face_config['search']['similarity_threshold']}")
    print("\n快捷键:")
    print("  q - 退出")
    print("  s - 保存查询图像")
    print("  r - 执行检索（需先保存查询图像）")
    print("\n正在初始化...")
    
    # 初始化识别器
    recognizer = FaceRecognizer(face_config)
    
    # 打开视频
    cap = cv2.VideoCapture(video_source if isinstance(video_source, str) and video_source.isdigit() 
                          else str(video_source))
    
    if not cap.isOpened():
        print(f"错误: 无法打开视频源")
        return
    
    print("开始处理...\n")
    
    fps_list = []
    frame_count = 0
    saved_query_image = None
    start_time_global = time.time()
    
    while True:
        start_time = time.time()
        
        ret, frame = cap.read()
        if not ret:
            print("视频结束或读取失败")
            break
        
        frame_count += 1
        current_time = time.time() - start_time_global
        
        # 处理
        faces, stored_info = recognizer.process_frame(frame, current_time)
        
        # 显示存储信息
        if stored_info:
            print(f"抓拍 {len(stored_info)} 张人脸 (总数: {recognizer.face_counter})")
        
        # 可视化
        display_config = face_config.get('display', {})
        vis_frame = recognizer.visualize(
            frame, faces,
            show_landmarks=display_config.get('show_landmarks', True),
            show_quality=display_config.get('show_quality', True)
        )
        
        # 计算FPS
        elapsed = time.time() - start_time
        fps = 1.0 / elapsed if elapsed > 0 else 0
        fps_list.append(fps)
        
        # 显示FPS
        avg_fps = np.mean(fps_list[-30:])
        cv2.putText(vis_frame, f"FPS: {avg_fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # 显示
        cv2.imshow('Face Recognition Demo', vis_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            saved_query_image = frame.copy()
            print("✓ 已保存查询图像")
        elif key == ord('r') and saved_query_image is not None:
            print("开始检索...")
            search_config = face_config.get('search', {})
            results = recognizer.search_face(
                saved_query_image,
                threshold=search_config.get('similarity_threshold', 0.6),
                top_k=search_config.get('top_k', 10)
            )
            print(f"检索到 {len(results)} 个相似人脸:")
            for result in results[:5]:
                print(f"  {result['rank']}. 相似度: {result['similarity']:.3f}, "
                      f"时间: {result['metadata']['timestamp']}")
    
    cap.release()
    cv2.destroyAllWindows()
    
    # 保存数据库
    if recognizer.face_counter > 0:
        print("\n保存人脸数据库...")
        db_path = Path('data/face_database')
        db_path.parent.mkdir(parents=True, exist_ok=True)
        recognizer.face_db.save(str(db_path))
        print(f"✓ 已保存 {recognizer.face_counter} 张人脸")
    
    print(f"\n处理完成:")
    print(f"  总帧数: {frame_count}")
    print(f"  平均FPS: {np.mean(fps_list):.1f}")
    print(f"  抓拍人脸: {recognizer.face_counter}")


def demo_both(config: dict):
    """同时演示排队检测和人脸识别（分屏显示）"""
    print("\n" + "="*60)
    print("双模式演示（排队检测 + 人脸识别）")
    print("="*60)
    print("注意: 需要两个视频源或摄像头")
    print("="*60)
    
    try:
        from queue_detection.detector import QueueDetector
        from face_recognition.recognizer import FaceRecognizer
    except ImportError as e:
        print(f"错误: 无法导入模块 - {e}")
        return
    
    queue_config = config['queue_detection']
    face_config = config['face_recognition']
    
    print("正在初始化...")
    
    # 初始化检测器
    queue_detector = QueueDetector(queue_config)
    face_recognizer = FaceRecognizer(face_config)
    
    # 打开视频源
    queue_source = queue_config['video_source']
    face_source = face_config['video_source']
    
    cap_queue = cv2.VideoCapture(queue_source if isinstance(queue_source, str) and queue_source.isdigit()
                                 else str(queue_source))
    cap_face = cv2.VideoCapture(face_source if isinstance(face_source, str) and face_source.isdigit()
                                else str(face_source))
    
    if not cap_queue.isOpened() or not cap_face.isOpened():
        print("错误: 无法打开视频源")
        return
    
    print("开始处理... (按 'q' 退出)\n")
    
    start_time = time.time()
    frame_count = 0
    
    while True:
        # 读取帧
        ret_queue, frame_queue = cap_queue.read()
        ret_face, frame_face = cap_face.read()
        
        if not ret_queue or not ret_face:
            break
        
        frame_count += 1
        current_time = time.time() - start_time
        
        # 排队检测
        tracks, queue_info, alerts = queue_detector.detect(frame_queue)
        vis_queue = queue_detector.visualize(frame_queue, tracks, queue_info, alerts)
        
        # 人脸识别
        faces, stored_info = face_recognizer.process_frame(frame_face, current_time)
        vis_face = face_recognizer.visualize(frame_face, faces)
        
        # 统一尺寸（便于拼接）
        h = max(vis_queue.shape[0], vis_face.shape[0])
        w = max(vis_queue.shape[1], vis_face.shape[1])
        
        vis_queue_resized = cv2.resize(vis_queue, (w//2, h//2))
        vis_face_resized = cv2.resize(vis_face, (w//2, h//2))
        
        # 水平拼接
        vis_combined = np.hstack([vis_queue_resized, vis_face_resized])
        
        # 添加标题
        cv2.putText(vis_combined, "Queue Detection", (20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv2.putText(vis_combined, "Face Recognition", (w//2 + 20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # 显示
        cv2.imshow('Airport Monitoring System - Dual Mode', vis_combined)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap_queue.release()
    cap_face.release()
    cv2.destroyAllWindows()
    
    print(f"\n处理完成: {frame_count} 帧")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='机场监控系统演示')
    parser.add_argument('--mode', type=str, default='queue',
                       choices=['queue', 'face', 'both'],
                       help='演示模式: queue(排队检测), face(人脸识别), both(双模式)')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                       help='配置文件路径')
    
    args = parser.parse_args()
    
    # 加载配置
    try:
        config = load_config(args.config)
    except FileNotFoundError:
        print(f"错误: 配置文件不存在: {args.config}")
        return
    except Exception as e:
        print(f"错误: 加载配置文件失败: {e}")
        return
    
    # 运行演示
    if args.mode == 'queue':
        demo_queue_detection(config)
    elif args.mode == 'face':
        demo_face_recognition(config)
    elif args.mode == 'both':
        demo_both(config)


if __name__ == '__main__':
    main()
