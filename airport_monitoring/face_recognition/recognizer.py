"""
人脸识别模块
实现基于RetinaFace + ArcFace的人脸检测、识别与检索
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import os
from pathlib import Path

try:
    import insightface
    from insightface.app import FaceAnalysis
except ImportError:
    print("警告: insightface未安装，请运行: pip install insightface")
    insightface = None
    FaceAnalysis = None

try:
    import faiss
except ImportError:
    print("警告: faiss未安装，请运行: pip install faiss-cpu 或 faiss-gpu")
    faiss = None


@dataclass
class Face:
    """人脸检测结果"""
    bbox: List[float]  # [x1, y1, x2, y2]
    landmarks: np.ndarray  # 5个关键点
    confidence: float
    embedding: Optional[np.ndarray] = None  # 特征向量
    quality: Optional[Dict] = None  # 质量评估
    

class FaceQualityFilter:
    """人脸质量过滤器"""
    
    def __init__(self, config: Dict):
        self.min_face_size = config.get('min_face_size', 80)
        self.max_angle = config.get('max_angle', 45)
        self.min_clarity = config.get('min_clarity', 30)
        self.enable_blur_check = config.get('enable_blur_check', True)
    
    def check_face_size(self, bbox: List[float]) -> bool:
        """检查人脸大小"""
        x1, y1, x2, y2 = bbox
        width = x2 - x1
        height = y2 - y1
        size = min(width, height)
        return size >= self.min_face_size
    
    def estimate_pose(self, landmarks: np.ndarray) -> Dict[str, float]:
        """估计人脸姿态角度（简化版本）"""
        # landmarks: [[x1,y1], [x2,y2], [x3,y3], [x4,y4], [x5,y5]]
        # 0: 左眼, 1: 右眼, 2: 鼻子, 3: 左嘴角, 4: 右嘴角
        
        left_eye = landmarks[0]
        right_eye = landmarks[1]
        nose = landmarks[2]
        left_mouth = landmarks[3]
        right_mouth = landmarks[4]
        
        # 计算yaw角度（左右转头）- 基于眼睛和鼻子的相对位置
        eye_center_x = (left_eye[0] + right_eye[0]) / 2
        nose_x = nose[0]
        face_width = abs(right_eye[0] - left_eye[0])
        
        if face_width > 0:
            yaw_ratio = abs(nose_x - eye_center_x) / face_width
            yaw = yaw_ratio * 90  # 粗略估计
        else:
            yaw = 0
        
        # 计算pitch角度（上下点头）- 基于眼睛和嘴巴的相对位置
        eye_center_y = (left_eye[1] + right_eye[1]) / 2
        mouth_center_y = (left_mouth[1] + right_mouth[1]) / 2
        
        # 这里简化处理，实际应该更复杂
        pitch = 0
        
        return {'yaw': yaw, 'pitch': pitch, 'roll': 0}
    
    def check_pose(self, landmarks: np.ndarray) -> bool:
        """检查姿态角度"""
        pose = self.estimate_pose(landmarks)
        return abs(pose['yaw']) < self.max_angle
    
    def calculate_clarity(self, face_img: np.ndarray) -> float:
        """计算清晰度（Laplacian方差）"""
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        return laplacian_var
    
    def check_clarity(self, face_img: np.ndarray) -> bool:
        """检查清晰度"""
        if not self.enable_blur_check:
            return True
        clarity = self.calculate_clarity(face_img)
        return clarity >= self.min_clarity
    
    def filter(self, face: Face, face_img: np.ndarray) -> Tuple[bool, Dict]:
        """
        过滤人脸质量
        
        Returns:
            is_valid: 是否有效
            quality: 质量信息
        """
        quality = {}
        
        # 检查人脸大小
        size_ok = self.check_face_size(face.bbox)
        quality['size_ok'] = size_ok
        
        # 检查姿态
        pose_ok = self.check_pose(face.landmarks)
        pose = self.estimate_pose(face.landmarks)
        quality['pose_ok'] = pose_ok
        quality['pose'] = pose
        
        # 检查清晰度
        clarity_ok = self.check_clarity(face_img)
        clarity = self.calculate_clarity(face_img)
        quality['clarity_ok'] = clarity_ok
        quality['clarity'] = clarity
        
        is_valid = size_ok and pose_ok and clarity_ok
        
        return is_valid, quality


class FaceDatabase:
    """人脸数据库（基于Faiss）"""
    
    def __init__(self, config: Dict):
        if faiss is None:
            raise RuntimeError("Faiss未安装，请运行: pip install faiss-cpu 或 faiss-gpu")
        
        self.feature_dim = 512  # ArcFace特征维度
        self.index_type = config.get('index_type', 'Flat')
        self.metric = config.get('metric', 'cosine')
        
        # 创建索引
        if self.index_type == 'Flat':
            if self.metric == 'cosine':
                self.index = faiss.IndexFlatIP(self.feature_dim)  # 内积（余弦相似度）
            else:
                self.index = faiss.IndexFlatL2(self.feature_dim)  # 欧氏距离
        else:
            # 可扩展其他索引类型
            self.index = faiss.IndexFlatIP(self.feature_dim)
        
        # 元数据存储
        self.metadata = []  # 存储每个特征对应的元数据
        
    def add(self, features: np.ndarray, metadata: List[Dict]):
        """
        添加人脸特征
        
        Args:
            features: 特征向量 (N, 512)
            metadata: 元数据列表
        """
        # 归一化特征（用于余弦相似度）
        if self.metric == 'cosine':
            features = features / np.linalg.norm(features, axis=1, keepdims=True)
        
        # 添加到索引
        self.index.add(features.astype(np.float32))
        
        # 保存元数据
        self.metadata.extend(metadata)
    
    def search(self, query_feature: np.ndarray, k: int = 10, 
               threshold: Optional[float] = None) -> List[Dict]:
        """
        检索相似人脸
        
        Args:
            query_feature: 查询特征向量 (512,)
            k: 返回Top-K结果
            threshold: 相似度阈值
            
        Returns:
            结果列表
        """
        # 归一化
        if self.metric == 'cosine':
            query_feature = query_feature / np.linalg.norm(query_feature)
        
        # 搜索
        query_feature = query_feature.reshape(1, -1).astype(np.float32)
        distances, indices = self.index.search(query_feature, k)
        
        # 整理结果
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx == -1:  # 无效索引
                continue
            
            # 转换距离为相似度
            if self.metric == 'cosine':
                similarity = float(dist)  # 内积即为余弦相似度
            else:
                similarity = 1.0 / (1.0 + float(dist))  # 距离转相似度
            
            # 阈值过滤
            if threshold is not None and similarity < threshold:
                continue
            
            result = {
                'rank': i + 1,
                'index': int(idx),
                'similarity': similarity,
                'distance': float(dist),
                'metadata': self.metadata[int(idx)]
            }
            results.append(result)
        
        return results
    
    def save(self, filepath: str):
        """保存数据库"""
        import pickle
        faiss.write_index(self.index, f"{filepath}.index")
        with open(f"{filepath}.metadata", 'wb') as f:
            pickle.dump(self.metadata, f)
    
    def load(self, filepath: str):
        """加载数据库"""
        import pickle
        self.index = faiss.read_index(f"{filepath}.index")
        with open(f"{filepath}.metadata", 'rb') as f:
            self.metadata = pickle.load(f)


class FaceRecognizer:
    """人脸识别器（主类）"""
    
    def __init__(self, config: Dict):
        """
        Args:
            config: 配置字典
        """
        if FaceAnalysis is None:
            raise RuntimeError("insightface未安装，请运行: pip install insightface")
        
        self.config = config
        
        # 初始化人脸分析器（包含检测和识别）
        self.app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640))
        
        # 初始化质量过滤器
        quality_config = config.get('quality_filter', {})
        self.quality_filter = FaceQualityFilter(quality_config)
        
        # 初始化人脸数据库
        db_config = config.get('face_database', {})
        self.face_db = FaceDatabase(db_config)
        
        # 抓拍配置
        capture_config = config.get('capture', {})
        self.capture_interval = capture_config.get('capture_interval', 5)
        self.save_faces = capture_config.get('save_faces', True)
        self.face_dir = Path(capture_config.get('face_dir', 'data/faces'))
        self.face_dir.mkdir(parents=True, exist_ok=True)
        
        self.last_capture_time = 0
        self.face_counter = 0
    
    def detect_faces(self, frame: np.ndarray) -> List[Face]:
        """
        检测人脸
        
        Args:
            frame: 输入图像
            
        Returns:
            人脸列表
        """
        # 使用insightface检测
        faces_detected = self.app.get(frame)
        
        # 转换为自定义Face对象
        faces = []
        for face in faces_detected:
            f = Face(
                bbox=face.bbox.tolist(),
                landmarks=face.kps,
                confidence=float(face.det_score),
                embedding=face.normed_embedding
            )
            faces.append(f)
        
        return faces
    
    def filter_faces(self, faces: List[Face], frame: np.ndarray) -> List[Face]:
        """
        过滤人脸质量
        
        Args:
            faces: 人脸列表
            frame: 原始图像
            
        Returns:
            有效人脸列表
        """
        valid_faces = []
        
        for face in faces:
            # 提取人脸图像
            x1, y1, x2, y2 = map(int, face.bbox)
            face_img = frame[y1:y2, x1:x2]
            
            if face_img.size == 0:
                continue
            
            # 质量检查
            is_valid, quality = self.quality_filter.filter(face, face_img)
            face.quality = quality
            
            if is_valid:
                valid_faces.append(face)
        
        return valid_faces
    
    def capture_and_store(self, faces: List[Face], frame: np.ndarray, 
                          timestamp: datetime) -> List[Dict]:
        """
        抓拍并存储人脸
        
        Args:
            faces: 人脸列表
            frame: 原始图像
            timestamp: 时间戳
            
        Returns:
            存储信息列表
        """
        stored_info = []
        
        for face in faces:
            self.face_counter += 1
            
            # 提取人脸图像
            x1, y1, x2, y2 = map(int, face.bbox)
            face_img = frame[y1:y2, x1:x2]
            
            # 保存人脸图片
            if self.save_faces:
                face_filename = f"face_{timestamp.strftime('%Y%m%d_%H%M%S')}_{self.face_counter}.jpg"
                face_path = self.face_dir / face_filename
                cv2.imwrite(str(face_path), face_img)
            else:
                face_filename = None
            
            # 准备元数据
            metadata = {
                'id': self.face_counter,
                'timestamp': timestamp.isoformat(),
                'bbox': face.bbox,
                'confidence': face.confidence,
                'quality': face.quality,
                'filename': face_filename
            }
            
            # 添加到数据库
            if face.embedding is not None:
                self.face_db.add(
                    face.embedding.reshape(1, -1),
                    [metadata]
                )
            
            stored_info.append(metadata)
        
        return stored_info
    
    def search_face(self, query_image: np.ndarray, threshold: float = 0.6, 
                    top_k: int = 10) -> List[Dict]:
        """
        检索相似人脸
        
        Args:
            query_image: 查询图像
            threshold: 相似度阈值
            top_k: 返回Top-K结果
            
        Returns:
            检索结果列表
        """
        # 检测人脸
        faces = self.detect_faces(query_image)
        
        if len(faces) == 0:
            return []
        
        # 使用第一个人脸的特征
        query_feature = faces[0].embedding
        
        # 检索
        results = self.face_db.search(query_feature, k=top_k, threshold=threshold)
        
        return results
    
    def process_frame(self, frame: np.ndarray, current_time: float) -> Tuple[List[Face], List[Dict]]:
        """
        处理一帧图像
        
        Args:
            frame: 输入图像
            current_time: 当前时间戳
            
        Returns:
            faces: 检测到的人脸
            stored_info: 存储信息
        """
        # 检测人脸
        faces = self.detect_faces(frame)
        
        # 质量过滤
        valid_faces = self.filter_faces(faces, frame)
        
        # 抓拍存储
        stored_info = []
        if current_time - self.last_capture_time >= self.capture_interval:
            timestamp = datetime.now()
            stored_info = self.capture_and_store(valid_faces, frame, timestamp)
            self.last_capture_time = current_time
        
        return valid_faces, stored_info
    
    def visualize(self, frame: np.ndarray, faces: List[Face], 
                  show_landmarks: bool = True, show_quality: bool = True) -> np.ndarray:
        """
        可视化结果
        
        Args:
            frame: 输入图像
            faces: 人脸列表
            show_landmarks: 显示关键点
            show_quality: 显示质量信息
            
        Returns:
            可视化图像
        """
        vis_frame = frame.copy()
        
        for face in faces:
            x1, y1, x2, y2 = map(int, face.bbox)
            
            # 绘制边界框
            color = (0, 255, 0)
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, 2)
            
            # 绘制关键点
            if show_landmarks and face.landmarks is not None:
                for landmark in face.landmarks:
                    cv2.circle(vis_frame, tuple(map(int, landmark)), 2, (0, 0, 255), -1)
            
            # 绘制质量信息
            if show_quality and face.quality is not None:
                quality = face.quality
                y_offset = y1 - 10
                
                # 显示清晰度
                if 'clarity' in quality:
                    clarity_text = f"Clarity: {quality['clarity']:.1f}"
                    clarity_color = (0, 255, 0) if quality['clarity_ok'] else (0, 0, 255)
                    cv2.putText(vis_frame, clarity_text, (x1, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, clarity_color, 1)
                    y_offset -= 15
                
                # 显示姿态
                if 'pose' in quality:
                    pose = quality['pose']
                    pose_text = f"Yaw: {pose['yaw']:.1f}"
                    pose_color = (0, 255, 0) if quality['pose_ok'] else (0, 0, 255)
                    cv2.putText(vis_frame, pose_text, (x1, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, pose_color, 1)
            
            # 显示置信度
            conf_text = f"{face.confidence:.2f}"
            cv2.putText(vis_frame, conf_text, (x1, y2 + 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # 显示统计信息
        info_text = f"Faces: {len(faces)} | Total: {self.face_counter}"
        cv2.putText(vis_frame, info_text, (10, frame.shape[0] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return vis_frame


def main():
    """测试函数"""
    import yaml
    import time
    
    # 加载配置
    with open('../config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    face_config = config['face_recognition']
    
    # 初始化识别器
    print("初始化人脸识别器...")
    recognizer = FaceRecognizer(face_config)
    
    # 打开视频
    video_source = face_config['video_source']
    
    # 如果是数字，转换为整数（摄像头ID）
    if isinstance(video_source, str) and video_source.isdigit():
        video_source = int(video_source)
    
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print(f"无法打开视频源: {video_source}")
        return
    
    print("开始处理视频...")
    print("按 'q' 退出")
    print("按 's' 保存当前帧用于检索测试")
    
    saved_query_image = None
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        current_time = time.time() - start_time
        
        # 处理
        faces, stored_info = recognizer.process_frame(frame, current_time)
        
        # 显示存储信息
        if stored_info:
            print(f"抓拍 {len(stored_info)} 张人脸")
        
        # 可视化
        display_config = face_config.get('display', {})
        vis_frame = recognizer.visualize(
            frame, faces,
            show_landmarks=display_config.get('show_landmarks', True),
            show_quality=display_config.get('show_quality', True)
        )
        
        # 显示
        cv2.imshow('Face Recognition', vis_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # 保存查询图像
            saved_query_image = frame.copy()
            print("已保存查询图像，输入 'r' 进行检索测试")
        elif key == ord('r') and saved_query_image is not None:
            # 检索测试
            print("开始检索...")
            search_config = face_config.get('search', {})
            results = recognizer.search_face(
                saved_query_image,
                threshold=search_config.get('similarity_threshold', 0.6),
                top_k=search_config.get('top_k', 10)
            )
            print(f"检索到 {len(results)} 个相似人脸:")
            for result in results[:5]:  # 显示前5个
                print(f"  - 相似度: {result['similarity']:.3f}, 时间: {result['metadata']['timestamp']}")
    
    cap.release()
    cv2.destroyAllWindows()
    
    # 保存数据库
    print("保存人脸数据库...")
    recognizer.face_db.save('data/face_database')
    print("完成!")


if __name__ == '__main__':
    main()
