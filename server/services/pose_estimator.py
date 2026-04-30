import mediapipe as mp
import numpy as np
import cv2
from typing import List, Dict, Tuple, Optional


class PoseEstimator:
    """姿态估计服务 - 使用 MediaPipe Pose 检测人体关键点"""

    # MediaPipe Pose 关键点索引
    LANDMARKS = {
        'nose': 0,
        'left_eye_inner': 1, 'left_eye': 2, 'left_eye_outer': 3,
        'right_eye_inner': 4, 'right_eye': 5, 'right_eye_outer': 6,
        'left_ear': 7, 'right_ear': 8,
        'mouth_left': 9, 'mouth_right': 10,
        'left_shoulder': 11, 'right_shoulder': 12,
        'left_elbow': 13, 'right_elbow': 14,
        'left_wrist': 15, 'right_wrist': 16,
        'left_pinky': 17, 'right_pinky': 18,
        'left_index': 19, 'right_index': 20,
        'left_thumb': 21, 'right_thumb': 22,
        'left_hip': 23, 'right_hip': 24,
        'left_knee': 25, 'right_knee': 26,
        'left_ankle': 27, 'right_ankle': 28,
        'left_heel': 29, 'right_heel': 30,
        'left_foot_index': 31, 'right_foot_index': 32,
    }

    def __init__(self, model_complexity=1, min_detection_confidence=0.5,
                 min_tracking_confidence=0.5):
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self.pose = self.mp_pose.Pose(
            model_complexity=model_complexity,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            enable_segmentation=False,
            static_image_mode=False,
        )

    def estimate_from_image(self, image: np.ndarray) -> Optional[Dict]:
        """
        从单张图片估计姿态

        Args:
            image: BGR格式的图片 (OpenCV格式)

        Returns:
            包含关键点坐标和可见性的字典，如果检测失败返回None
        """
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_image)

        if not results.pose_landmarks:
            return None

        return self._parse_landmarks(results.pose_landmarks, image.shape)

    def estimate_from_frames(self, frames: List[np.ndarray]) -> List[Dict]:
        """
        从视频帧序列估计姿态

        Args:
            frames: BGR格式的图片列表

        Returns:
            每帧的关键点数据列表
        """
        results = []
        for frame in frames:
            landmarks = self.estimate_from_image(frame)
            if landmarks:
                results.append(landmarks)
        return results

    def _parse_landmarks(self, pose_landmarks, image_shape) -> Dict:
        """解析MediaPipe输出的关键点数据"""
        h, w = image_shape[:2]
        landmarks = {}

        for name, idx in self.LANDMARKS.items():
            lm = pose_landmarks.landmark[idx]
            landmarks[name] = {
                'x': lm.x * w,  # 像素坐标
                'y': lm.y * h,
                'z': lm.z,  # 深度（相对值）
                'visibility': lm.visibility,  # 可见性置信度
                'normalized_x': lm.x,  # 归一化坐标 [0, 1]
                'normalized_y': lm.y,
            }

        return {
            'landmarks': landmarks,
            'image_size': {'width': w, 'height': h},
        }

    def draw_landmarks(self, image: np.ndarray, landmarks_data: Dict) -> np.ndarray:
        """在图片上绘制骨骼姿态"""
        annotated = image.copy()

        # 重新构建 MediaPipe 格式用于绘制
        mp_landmarks = self.mp_pose.PoseLandmark

        # 绘制连接线
        connections = self.mp_pose.POSE_CONNECTIONS
        lm = landmarks_data['landmarks']
        h, w = image.shape[:2]

        for connection in connections:
            start_idx, end_idx = connection
            start_name = self._idx_to_name(start_idx)
            end_name = self._idx_to_name(end_idx)

            if start_name and end_name and start_name in lm and end_name in lm:
                start = lm[start_name]
                end = lm[end_name]

                if start['visibility'] > 0.5 and end['visibility'] > 0.5:
                    pt1 = (int(start['x']), int(start['y']))
                    pt2 = (int(end['x']), int(end['y']))
                    cv2.line(annotated, pt1, pt2, (0, 255, 0), 2)

        # 绘制关键点
        for name, point in lm.items():
            if point['visibility'] > 0.5:
                cv2.circle(annotated, (int(point['x']), int(point['y'])),
                           4, (0, 0, 255), -1)

        return annotated

    def _idx_to_name(self, idx: int) -> Optional[str]:
        """将MediaPipe索引转换为名称"""
        for name, i in self.LANDMARKS.items():
            if i == idx:
                return name
        return None

    def release(self):
        """释放资源"""
        self.pose.close()
