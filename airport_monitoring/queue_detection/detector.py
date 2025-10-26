"""
排队检测模块
实现基于YOLOv8 + DeepSORT的排队时长检测
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import time

try:
    from ultralytics import YOLO
except ImportError:
    print("警告: ultralytics未安装，请运行: pip install ultralytics")
    YOLO = None


@dataclass
class Detection:
    """检测结果"""
    bbox: List[float]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    class_name: str


@dataclass
class Track:
    """追踪目标"""
    track_id: int
    bbox: List[float]
    confidence: float
    class_name: str
    center: Tuple[float, float]
    enter_time: Optional[datetime] = None
    exit_time: Optional[datetime] = None
    in_queue: bool = False
    queue_duration: float = 0.0


class ROIManager:
    """ROI区域管理器"""
    
    def __init__(self, roi_configs: List[Dict]):
        """
        Args:
            roi_configs: ROI配置列表
        """
        self.roi_areas = []
        for config in roi_configs:
            if config.get('enabled', True):
                self.roi_areas.append({
                    'name': config['name'],
                    'points': np.array(config['points'], dtype=np.float32)
                })
    
    def denormalize_points(self, points: np.ndarray, frame_shape: Tuple[int, int]) -> np.ndarray:
        """反归一化坐标"""
        h, w = frame_shape[:2]
        denorm_points = points.copy()
        denorm_points[:, 0] *= w
        denorm_points[:, 1] *= h
        return denorm_points.astype(np.int32)
    
    def is_point_in_roi(self, point: Tuple[float, float], roi_points: np.ndarray) -> bool:
        """判断点是否在ROI内"""
        return cv2.pointPolygonTest(roi_points, point, False) >= 0
    
    def filter_tracks_by_roi(self, tracks: List[Track], frame_shape: Tuple[int, int]) -> List[Track]:
        """根据ROI过滤追踪目标"""
        filtered_tracks = []
        
        for track in tracks:
            in_any_roi = False
            for roi in self.roi_areas:
                roi_points = self.denormalize_points(roi['points'], frame_shape)
                if self.is_point_in_roi(track.center, roi_points):
                    in_any_roi = True
                    break
            
            if in_any_roi:
                filtered_tracks.append(track)
        
        return filtered_tracks
    
    def draw_roi(self, frame: np.ndarray, color: Tuple[int, int, int] = (0, 255, 0), 
                 thickness: int = 2) -> np.ndarray:
        """绘制ROI区域"""
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        
        for roi in self.roi_areas:
            points = self.denormalize_points(roi['points'], (h, w))
            cv2.polylines(frame_copy, [points], True, color, thickness)
            
            # 绘制区域名称
            text_pos = tuple(points[0])
            cv2.putText(frame_copy, roi['name'], text_pos, 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame_copy


class SimpleTracker:
    """简化的目标追踪器（替代DeepSORT的简单实现）"""
    
    def __init__(self, max_age: int = 30, min_hits: int = 3, iou_threshold: float = 0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.tracks = {}
        self.next_id = 1
        self.frame_count = 0
    
    def _compute_iou(self, bbox1: List[float], bbox2: List[float]) -> float:
        """计算IOU"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # 计算交集
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        inter_area = (x2_i - x1_i) * (y2_i - y1_i)
        
        # 计算并集
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union_area = area1 + area2 - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0
    
    def update(self, detections: List[Detection]) -> List[Track]:
        """更新追踪"""
        self.frame_count += 1
        
        # 匹配检测与现有追踪
        matched_tracks = []
        unmatched_detections = list(range(len(detections)))
        
        for track_id, track_info in list(self.tracks.items()):
            best_iou = 0
            best_det_idx = -1
            
            for det_idx in unmatched_detections:
                iou = self._compute_iou(track_info['bbox'], detections[det_idx].bbox)
                if iou > best_iou and iou > self.iou_threshold:
                    best_iou = iou
                    best_det_idx = det_idx
            
            if best_det_idx >= 0:
                # 更新追踪
                det = detections[best_det_idx]
                track_info['bbox'] = det.bbox
                track_info['confidence'] = det.confidence
                track_info['hits'] += 1
                track_info['age'] = 0
                track_info['center'] = self._get_center(det.bbox)
                unmatched_detections.remove(best_det_idx)
                
                if track_info['hits'] >= self.min_hits:
                    matched_tracks.append(Track(
                        track_id=track_id,
                        bbox=det.bbox,
                        confidence=det.confidence,
                        class_name=det.class_name,
                        center=track_info['center']
                    ))
            else:
                # 未匹配，增加age
                track_info['age'] += 1
                if track_info['age'] > self.max_age:
                    del self.tracks[track_id]
        
        # 为未匹配的检测创建新追踪
        for det_idx in unmatched_detections:
            det = detections[det_idx]
            self.tracks[self.next_id] = {
                'bbox': det.bbox,
                'confidence': det.confidence,
                'class_name': det.class_name,
                'center': self._get_center(det.bbox),
                'hits': 1,
                'age': 0
            }
            self.next_id += 1
        
        return matched_tracks
    
    def _get_center(self, bbox: List[float]) -> Tuple[float, float]:
        """获取bbox中心点"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)


class QueueAnalyzer:
    """排队分析器"""
    
    def __init__(self, speed_threshold: float = 0.5, min_stay_time: float = 2.0):
        self.speed_threshold = speed_threshold
        self.min_stay_time = min_stay_time
        self.track_history = {}  # {track_id: {'positions': [], 'timestamps': []}}
        self.queue_info = {}     # {track_id: {'enter_time': datetime, 'is_queuing': bool}}
    
    def analyze(self, tracks: List[Track], fps: float = 30.0) -> Dict:
        """分析排队行为"""
        current_time = datetime.now()
        
        for track in tracks:
            track_id = track.track_id
            
            # 初始化追踪历史
            if track_id not in self.track_history:
                self.track_history[track_id] = {
                    'positions': [],
                    'timestamps': []
                }
            
            # 记录位置和时间
            self.track_history[track_id]['positions'].append(track.center)
            self.track_history[track_id]['timestamps'].append(current_time)
            
            # 保留最近的历史（如最近30帧）
            if len(self.track_history[track_id]['positions']) > 30:
                self.track_history[track_id]['positions'].pop(0)
                self.track_history[track_id]['timestamps'].pop(0)
            
            # 计算移动速度
            speed = self._calculate_speed(track_id)
            
            # 判断是否在排队
            is_queuing = speed < self.speed_threshold
            
            # 更新排队信息
            if track_id not in self.queue_info:
                if is_queuing:
                    self.queue_info[track_id] = {
                        'enter_time': current_time,
                        'is_queuing': True,
                        'duration': 0.0
                    }
            else:
                if is_queuing:
                    self.queue_info[track_id]['is_queuing'] = True
                    duration = (current_time - self.queue_info[track_id]['enter_time']).total_seconds()
                    self.queue_info[track_id]['duration'] = duration
                else:
                    # 离开排队区域
                    if self.queue_info[track_id]['is_queuing']:
                        self.queue_info[track_id]['is_queuing'] = False
        
        # 清理已消失的追踪
        active_track_ids = {track.track_id for track in tracks}
        for track_id in list(self.queue_info.keys()):
            if track_id not in active_track_ids:
                del self.queue_info[track_id]
                if track_id in self.track_history:
                    del self.track_history[track_id]
        
        return self.queue_info
    
    def _calculate_speed(self, track_id: int) -> float:
        """计算移动速度（像素/帧）"""
        history = self.track_history[track_id]
        if len(history['positions']) < 2:
            return 0.0
        
        # 计算最近几帧的平均速度
        positions = history['positions'][-10:]  # 最近10帧
        total_dist = 0.0
        for i in range(1, len(positions)):
            dist = np.linalg.norm(np.array(positions[i]) - np.array(positions[i-1]))
            total_dist += dist
        
        avg_speed = total_dist / len(positions) if len(positions) > 1 else 0.0
        return avg_speed


class QueueDetector:
    """排队检测器（主类）"""
    
    def __init__(self, config: Dict):
        """
        Args:
            config: 配置字典
        """
        self.config = config
        
        # 初始化YOLOv8
        if YOLO is None:
            raise RuntimeError("YOLOv8未安装，请运行: pip install ultralytics")
        
        model_path = config.get('yolo_model', 'yolov8n.pt')
        self.detector = YOLO(model_path)
        self.conf_threshold = config.get('confidence_threshold', 0.5)
        
        # 初始化追踪器
        tracker_config = config.get('deepsort', {})
        self.tracker = SimpleTracker(
            max_age=tracker_config.get('max_age', 30),
            min_hits=tracker_config.get('min_hits', 3),
            iou_threshold=tracker_config.get('iou_threshold', 0.3)
        )
        
        # 初始化ROI管理器
        roi_areas = config.get('roi_areas', [])
        self.roi_manager = ROIManager(roi_areas)
        
        # 初始化排队分析器
        behavior_config = config.get('queue_behavior', {})
        self.queue_analyzer = QueueAnalyzer(
            speed_threshold=behavior_config.get('speed_threshold', 0.5),
            min_stay_time=behavior_config.get('min_stay_time', 2.0)
        )
        
        # 告警配置
        self.alert_threshold = config.get('alert', {}).get('duration_threshold', 480)
    
    def detect(self, frame: np.ndarray) -> Tuple[List[Track], Dict, List[Dict]]:
        """
        检测一帧图像
        
        Args:
            frame: 输入图像
            
        Returns:
            tracks: 追踪结果
            queue_info: 排队信息
            alerts: 告警列表
        """
        # 1. YOLOv8检测
        results = self.detector(frame, conf=self.conf_threshold, verbose=False)
        
        # 2. 提取检测结果（只保留person类别）
        detections = []
        if len(results) > 0:
            boxes = results[0].boxes
            for box in boxes:
                class_id = int(box.cls[0])
                class_name = results[0].names[class_id]
                
                # 只检测人员
                if class_name == 'person':
                    detections.append(Detection(
                        bbox=box.xyxy[0].cpu().numpy().tolist(),
                        confidence=float(box.conf[0]),
                        class_id=class_id,
                        class_name=class_name
                    ))
        
        # 3. 目标追踪
        tracks = self.tracker.update(detections)
        
        # 4. ROI过滤
        queue_tracks = self.roi_manager.filter_tracks_by_roi(tracks, frame.shape)
        
        # 5. 排队分析
        queue_info = self.queue_analyzer.analyze(queue_tracks)
        
        # 6. 生成告警
        alerts = self._check_alerts(queue_info)
        
        return tracks, queue_info, alerts
    
    def _check_alerts(self, queue_info: Dict) -> List[Dict]:
        """检查告警"""
        alerts = []
        for track_id, info in queue_info.items():
            if info['is_queuing'] and info['duration'] > self.alert_threshold:
                alerts.append({
                    'track_id': track_id,
                    'duration': info['duration'],
                    'message': f"旅客 {track_id} 排队时长超过 {self.alert_threshold}秒"
                })
        return alerts
    
    def visualize(self, frame: np.ndarray, tracks: List[Track], 
                  queue_info: Dict, alerts: List[Dict]) -> np.ndarray:
        """可视化结果"""
        vis_frame = frame.copy()
        
        # 绘制ROI
        vis_frame = self.roi_manager.draw_roi(vis_frame)
        
        # 绘制追踪结果
        for track in tracks:
            x1, y1, x2, y2 = map(int, track.bbox)
            track_id = track.track_id
            
            # 判断是否在排队
            is_queuing = track_id in queue_info and queue_info[track_id]['is_queuing']
            color = (0, 255, 0) if is_queuing else (255, 0, 0)
            
            # 绘制边界框
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, 2)
            
            # 绘制ID和信息
            label = f"ID:{track_id}"
            if is_queuing:
                duration = queue_info[track_id]['duration']
                label += f" {duration:.1f}s"
            
            cv2.putText(vis_frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # 绘制告警
        if alerts:
            y_offset = 30
            for alert in alerts:
                cv2.putText(vis_frame, f"⚠ {alert['message']}", (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                y_offset += 30
        
        # 绘制统计信息
        info_text = f"Tracks: {len(tracks)} | Queuing: {len(queue_info)}"
        cv2.putText(vis_frame, info_text, (10, frame.shape[0] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return vis_frame


def main():
    """测试函数"""
    import yaml
    
    # 加载配置
    with open('../config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    queue_config = config['queue_detection']
    
    # 初始化检测器
    detector = QueueDetector(queue_config)
    
    # 打开视频
    video_source = queue_config['video_source']
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print(f"无法打开视频源: {video_source}")
        return
    
    print("开始处理视频...")
    print("按 'q' 退出")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # 检测
        tracks, queue_info, alerts = detector.detect(frame)
        
        # 可视化
        vis_frame = detector.visualize(frame, tracks, queue_info, alerts)
        
        # 显示
        cv2.imshow('Queue Detection', vis_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
