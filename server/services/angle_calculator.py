import numpy as np
from typing import Dict, Tuple, Optional


class AngleCalculator:
    """关节角度计算工具"""

    @staticmethod
    def calculate_angle(point_a: Dict, point_b: Dict, point_c: Dict) -> float:
        """
        计算三个点形成的角度（角度制）

        Args:
            point_a: 第一个点 {'x': float, 'y': float}
            point_b: 顶点（关节位置） {'x': float, 'y': float}
            point_c: 第三个点 {'x': float, 'y': float}

        Returns:
            角度值（0-180度）
        """
        a = np.array([point_a['x'], point_a['y']])
        b = np.array([point_b['x'], point_b['y']])
        c = np.array([point_c['x'], point_c['y']])

        ba = a - b
        bc = c - b

        cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-6)
        cosine = np.clip(cosine, -1.0, 1.0)
        angle = np.degrees(np.arccos(cosine))

        return float(angle)

    @staticmethod
    def calculate_angle_2d(x1, y1, x2, y2) -> float:
        """计算两点连线与水平线的夹角"""
        dx = x2 - x1
        dy = y2 - y1
        angle = np.degrees(np.arctan2(abs(dy), abs(dx)))
        return float(angle)

    @staticmethod
    def calculate_vertical_angle(point_top: Dict, point_bottom: Dict) -> float:
        """计算两点连线与垂直线的夹角"""
        dx = point_bottom['x'] - point_top['x']
        dy = point_bottom['y'] - point_top['y']
        # 垂直线角度为90度
        angle = np.degrees(np.arctan2(abs(dx), abs(dy)))
        return float(angle)

    @staticmethod
    def calculate_distance(point_a: Dict, point_b: Dict) -> float:
        """计算两点之间的距离（像素）"""
        dx = point_a['x'] - point_b['x']
        dy = point_a['y'] - point_b['y']
        return float(np.sqrt(dx**2 + dy**2))

    @staticmethod
    def calculate_normalized_distance(point_a: Dict, point_b: Dict) -> float:
        """计算归一化距离（0-1）"""
        dx = point_a['normalized_x'] - point_b['normalized_x']
        dy = point_a['normalized_y'] - point_b['normalized_y']
        return float(np.sqrt(dx**2 + dy**2))

    @staticmethod
    def get_body_angles(landmarks: Dict) -> Dict[str, float]:
        """
        计算全身主要关节角度

        Args:
            landmarks: 姿态关键点数据

        Returns:
            各关节角度字典
        """
        lm = landmarks
        angles = {}

        # 左肘角度 (肩膀-肘-手腕)
        angles['left_elbow'] = AngleCalculator.calculate_angle(
            lm['left_shoulder'], lm['left_elbow'], lm['left_wrist']
        )

        # 右肘角度
        angles['right_elbow'] = AngleCalculator.calculate_angle(
            lm['right_shoulder'], lm['right_elbow'], lm['right_wrist']
        )

        # 左膝角度 (髋-膝-踝)
        angles['left_knee'] = AngleCalculator.calculate_angle(
            lm['left_hip'], lm['left_knee'], lm['left_ankle']
        )

        # 右膝角度
        angles['right_knee'] = AngleCalculator.calculate_angle(
            lm['right_hip'], lm['right_knee'], lm['right_ankle']
        )

        # 左髋角度 (肩膀-髋-膝)
        angles['left_hip'] = AngleCalculator.calculate_angle(
            lm['left_shoulder'], lm['left_hip'], lm['left_knee']
        )

        # 右髋角度
        angles['right_hip'] = AngleCalculator.calculate_angle(
            lm['right_shoulder'], lm['right_hip'], lm['right_knee']
        )

        # 左肩角度 (肘-肩-髋)
        angles['left_shoulder'] = AngleCalculator.calculate_angle(
            lm['left_elbow'], lm['left_shoulder'], lm['left_hip']
        )

        # 右肩角度
        angles['right_shoulder'] = AngleCalculator.calculate_angle(
            lm['right_elbow'], lm['right_shoulder'], lm['right_hip']
        )

        # 躯干倾斜角度 (肩膀中点到髋部中点与垂直线的夹角)
        shoulder_mid = {
            'x': (lm['left_shoulder']['x'] + lm['right_shoulder']['x']) / 2,
            'y': (lm['left_shoulder']['y'] + lm['right_shoulder']['y']) / 2,
        }
        hip_mid = {
            'x': (lm['left_hip']['x'] + lm['right_hip']['x']) / 2,
            'y': (lm['left_hip']['y'] + lm['right_hip']['y']) / 2,
        }
        angles['trunk_lean'] = AngleCalculator.calculate_vertical_angle(
            shoulder_mid, hip_mid
        )

        # 身体重心位置
        angles['center_of_gravity'] = {
            'x': (shoulder_mid['x'] + hip_mid['x']) / 2,
            'y': (shoulder_mid['y'] + hip_mid['y']) / 2,
        }

        return angles

    @staticmethod
    def get_limb_positions(landmarks: Dict) -> Dict[str, str]:
        """
        判断四肢位置状态

        Returns:
            各肢体的状态描述
        """
        lm = landmarks
        positions = {}

        # 判断手臂是否伸直
        left_elbow_angle = AngleCalculator.calculate_angle(
            lm['left_shoulder'], lm['left_elbow'], lm['left_wrist']
        )
        right_elbow_angle = AngleCalculator.calculate_angle(
            lm['right_shoulder'], lm['right_elbow'], lm['right_wrist']
        )

        positions['left_arm'] = 'straight' if left_elbow_angle > 150 else 'bent'
        positions['right_arm'] = 'straight' if right_elbow_angle > 150 else 'bent'

        # 判断腿是否伸直
        left_knee_angle = AngleCalculator.calculate_angle(
            lm['left_hip'], lm['left_knee'], lm['left_ankle']
        )
        right_knee_angle = AngleCalculator.calculate_angle(
            lm['right_hip'], lm['right_knee'], lm['right_ankle']
        )

        positions['left_leg'] = 'straight' if left_knee_angle > 150 else 'bent'
        positions['right_leg'] = 'straight' if right_knee_angle > 150 else 'bent'

        # 判断身体重心高低
        hip_avg_y = (lm['left_hip']['normalized_y'] + lm['right_hip']['normalized_y']) / 2
        shoulder_avg_y = (lm['left_shoulder']['normalized_y'] + lm['right_shoulder']['normalized_y']) / 2
        ankle_avg_y = (lm['left_ankle']['normalized_y'] + lm['right_ankle']['normalized_y']) / 2

        # 重心位置相对于身体的比例
        body_height = ankle_avg_y - shoulder_avg_y
        if body_height > 0:
            hip_ratio = (hip_avg_y - shoulder_avg_y) / body_height
            positions['center_of_gravity'] = 'high' if hip_ratio < 0.4 else 'normal' if hip_ratio < 0.6 else 'low'
        else:
            positions['center_of_gravity'] = 'unknown'

        return positions
