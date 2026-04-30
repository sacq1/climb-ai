import numpy as np
from typing import Dict, List, Tuple
from services.angle_calculator import AngleCalculator


class TechniqueAnalyzer:
    """攀岩技术分析引擎"""

    # 评分权重
    WEIGHTS = {
        'center_of_gravity': 0.20,
        'footwork': 0.20,
        'handwork': 0.15,
        'body_position': 0.20,
        'dynamic_movement': 0.10,
        'efficiency': 0.15,
    }

    # 问题类型
    PROBLEM_TYPES = {
        'HIGH_CENTER_OF_GRAVITY': {
            'name': '重心过高',
            'description': '臀部位置太高，导致脚部压力不足，手臂负担过重',
            'suggestion': '尝试降低臀部位置，让重心更多地转移到脚上',
            'severity': 'high',
        },
        'ARM_OVERBENDING': {
            'name': '手臂过度弯曲',
            'description': '手臂弯曲过多，消耗大量体力',
            'suggestion': '尽量伸直手臂，利用骨骼支撑体重，减少肌肉消耗',
            'severity': 'high',
        },
        'BODY_AWAY_FROM_WALL': {
            'name': '身体远离岩壁',
            'description': '身体离岩壁太远，增加手臂负担',
            'suggestion': '将身体靠近岩壁，让重心贴近墙面',
            'severity': 'medium',
        },
        'FOOT_INACCURACY': {
            'name': '脚部踩点不准确',
            'description': '脚尖没有准确踩在支点上',
            'suggestion': '注意用脚尖精确踩点，眼睛确认位置后再发力',
            'severity': 'medium',
        },
        'THREE_POINT_LOSS': {
            'name': '三点固定缺失',
            'description': '移动时没有保持三点接触岩壁',
            'suggestion': '移动前确保三个肢体稳固支撑，再移动第四个',
            'severity': 'high',
        },
        'EXCESSIVE_DYNAMIC': {
            'name': '过度使用动态动作',
            'description': '不必要的跳跃或甩动，浪费体力',
            'suggestion': '优先使用静态技术，只在必要时使用动态动作',
            'severity': 'medium',
        },
        'UNEVEN_FORCE': {
            'name': '发力不均匀',
            'description': '过度依赖单侧手臂或腿',
            'suggestion': '注意左右均衡发力，合理分配体力',
            'severity': 'low',
        },
        'POOR_BREATHING': {
            'name': '呼吸不规律',
            'description': '紧张时屏住呼吸，影响体力恢复',
            'suggestion': '保持均匀呼吸，发力时呼气，休息时深呼吸',
            'severity': 'low',
        },
    }

    def __init__(self):
        self.angle_calc = AngleCalculator()

    def analyze_frame(self, landmarks: Dict) -> Dict:
        """
        分析单帧的姿态数据

        Args:
            landmarks: 姿态关键点数据

        Returns:
            分析结果，包含评分和问题列表
        """
        angles = self.angle_calc.get_body_angles(landmarks['landmarks'])
        positions = self.angle_calc.get_limb_positions(landmarks['landmarks'])
        lm = landmarks['landmarks']

        # 分析各个维度
        scores = {
            'center_of_gravity': self._score_center_of_gravity(angles, positions, lm),
            'footwork': self._score_footwork(angles, positions, lm),
            'handwork': self._score_handwork(angles, positions, lm),
            'body_position': self._score_body_position(angles, positions, lm),
            'dynamic_movement': self._score_dynamic_movement(angles, positions, lm),
            'efficiency': self._score_efficiency(angles, positions, lm),
        }

        # 计算总分
        total_score = sum(
            scores[k] * self.WEIGHTS[k] for k in scores
        )

        # 检测问题
        problems = self._detect_problems(angles, positions, lm)

        return {
            'total_score': round(total_score, 1),
            'scores': {k: round(v, 1) for k, v in scores.items()},
            'problems': problems,
            'angles': {k: round(v, 1) if isinstance(v, float) else v
                       for k, v in angles.items()},
            'positions': positions,
        }

    def analyze_sequence(self, frames_data: List[Dict]) -> Dict:
        """
        分析连续帧序列，给出综合评价

        Args:
            frames_data: 多帧的分析结果列表

        Returns:
            综合分析结果
        """
        if not frames_data:
            return {'error': 'No valid frames to analyze'}

        # 汇总各帧分数
        all_scores = {k: [] for k in self.WEIGHTS}
        all_problems = []

        for frame in frames_data:
            for k in all_scores:
                if k in frame.get('scores', {}):
                    all_scores[k].append(frame['scores'][k])
            all_problems.extend(frame.get('problems', []))

        # 计算平均分
        avg_scores = {}
        for k, scores in all_scores.items():
            if scores:
                avg_scores[k] = round(np.mean(scores), 1)
            else:
                avg_scores[k] = 0

        total_score = sum(
            avg_scores[k] * self.WEIGHTS[k] for k in avg_scores
        )

        # 统计问题频率
        problem_freq = {}
        for prob in all_problems:
            ptype = prob['type']
            if ptype not in problem_freq:
                problem_freq[ptype] = {
                    'count': 0,
                    'info': self.PROBLEM_TYPES.get(ptype, {}),
                }
            problem_freq[ptype]['count'] += 1

        # 按频率排序问题
        sorted_problems = sorted(
            problem_freq.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        # 生成改进建议
        improvements = self._generate_improvements(avg_scores, sorted_problems)

        return {
            'total_score': round(total_score, 1),
            'scores': avg_scores,
            'grade': self._get_grade(total_score),
            'problems_summary': [
                {
                    'type': ptype,
                    'name': info['info'].get('name', ptype),
                    'description': info['info'].get('description', ''),
                    'suggestion': info['info'].get('suggestion', ''),
                    'frequency': info['count'],
                    'percentage': round(info['count'] / len(frames_data) * 100, 1),
                    'severity': info['info'].get('severity', 'low'),
                }
                for ptype, info in sorted_problems
            ],
            'improvements': improvements,
            'frame_count': len(frames_data),
        }

    def _score_center_of_gravity(self, angles, positions, lm) -> float:
        """重心控制评分"""
        score = 80.0

        # 检查重心是否过高
        if positions.get('center_of_gravity') == 'high':
            score -= 25

        # 检查躯干倾斜
        trunk_lean = angles.get('trunk_lean', 0)
        if trunk_lean > 20:
            score -= 15
        elif trunk_lean > 10:
            score -= 5

        # 检查髋部是否贴近岩壁
        hip_mid_y = (lm['left_hip']['normalized_y'] + lm['right_hip']['normalized_y']) / 2
        shoulder_mid_y = (lm['left_shoulder']['normalized_y'] + lm['right_shoulder']['normalized_y']) / 2
        if hip_mid_y < shoulder_mid_y - 0.1:  # 髋部高于肩膀太多
            score -= 20

        return max(0, min(100, score))

    def _score_footwork(self, angles, positions, lm) -> float:
        """脚法评分"""
        score = 80.0

        # 检查膝盖角度（合理的膝盖弯曲）
        left_knee = angles.get('left_knee', 180)
        right_knee = angles.get('right_knee', 180)

        # 膝盖过度弯曲扣分
        if left_knee < 60 or right_knee < 60:
            score -= 15

        # 检查脚踝位置
        left_ankle_x = lm['left_ankle']['normalized_x']
        right_ankle_x = lm['right_ankle']['normalized_x']
        left_knee_x = lm['left_knee']['normalized_x']
        right_knee_x = lm['right_knee']['normalized_x']

        # 膝盖不应超过脚尖太多
        if abs(left_knee_x - left_ankle_x) > 0.1:
            score -= 10
        if abs(right_knee_x - right_ankle_x) > 0.1:
            score -= 10

        return max(0, min(100, score))

    def _score_handwork(self, angles, positions, lm) -> float:
        """手法评分"""
        score = 80.0

        # 检查手臂是否过度弯曲
        if positions.get('left_arm') == 'bent':
            left_elbow = angles.get('left_elbow', 180)
            if left_elbow < 90:
                score -= 20  # 严重弯曲
            elif left_elbow < 120:
                score -= 10  # 中度弯曲

        if positions.get('right_arm') == 'bent':
            right_elbow = angles.get('right_elbow', 180)
            if right_elbow < 90:
                score -= 20
            elif right_elbow < 120:
                score -= 10

        # 检查肩膀角度（手臂不应过度外展）
        left_shoulder = angles.get('left_shoulder', 90)
        right_shoulder = angles.get('right_shoulder', 90)
        if left_shoulder > 150 or right_shoulder > 150:
            score -= 10

        return max(0, min(100, score))

    def _score_body_position(self, angles, positions, lm) -> float:
        """身体姿态评分"""
        score = 80.0

        # 检查身体是否贴近岩壁
        # 通过肩膀和髋部的Z轴距离判断
        shoulder_z = (lm['left_shoulder']['z'] + lm['right_shoulder']['z']) / 2
        hip_z = (lm['left_hip']['z'] + lm['right_hip']['z']) / 2

        # 检查躯干扭转
        left_shoulder_x = lm['left_shoulder']['normalized_x']
        right_shoulder_x = lm['right_shoulder']['normalized_x']
        left_hip_x = lm['left_hip']['normalized_x']
        right_hip_x = lm['right_hip']['normalized_x']

        shoulder_width = abs(right_shoulder_x - left_shoulder_x)
        hip_width = abs(right_hip_x - left_hip_x)

        # 肩膀和髋部应该基本平行
        if shoulder_width > 0 and hip_width > 0:
            width_ratio = max(shoulder_width, hip_width) / min(shoulder_width, hip_width)
            if width_ratio > 1.5:
                score -= 15  # 严重扭转

        # 检查三点固定
        # 简化判断：检查是否至少有三个肢体在支撑
        support_count = 0
        for part in ['left_wrist', 'right_wrist', 'left_ankle', 'right_ankle']:
            if lm[part]['visibility'] > 0.5:
                support_count += 1

        if support_count < 3:
            score -= 20

        return max(0, min(100, score))

    def _score_dynamic_movement(self, angles, positions, lm) -> float:
        """动态动作评分"""
        score = 85.0  # 默认较高，因为静态分析难以判断动态

        # 检查是否有明显的动态动作特征
        # 身体大幅度摆动
        trunk_lean = angles.get('trunk_lean', 0)
        if trunk_lean > 30:
            score -= 20  # 可能是动态动作导致的大幅摆动

        # 检查手臂是否在伸展状态（可能是伸手够点）
        if positions.get('left_arm') == 'straight' and positions.get('right_arm') == 'straight':
            # 双手都伸直可能是在做动态动作
            score -= 5

        return max(0, min(100, score))

    def _score_efficiency(self, angles, positions, lm) -> float:
        """效率评分"""
        score = 80.0

        # 检查是否有不必要的动作
        # 手臂过度弯曲表示效率低
        bent_count = 0
        if positions.get('left_arm') == 'bent':
            bent_count += 1
        if positions.get('right_arm') == 'bent':
            bent_count += 1

        if bent_count == 2:
            score -= 20  # 双臂都弯曲，效率很低

        # 检查重心是否稳定
        if positions.get('center_of_gravity') == 'high':
            score -= 15

        return max(0, min(100, score))

    def _detect_problems(self, angles, positions, lm) -> List[Dict]:
        """检测技术问题"""
        problems = []

        # 1. 重心过高
        if positions.get('center_of_gravity') == 'high':
            problems.append({
                'type': 'HIGH_CENTER_OF_GRAVITY',
                'confidence': 0.8,
            })

        # 2. 手臂过度弯曲
        left_elbow = angles.get('left_elbow', 180)
        right_elbow = angles.get('right_elbow', 180)
        if left_elbow < 90 or right_elbow < 90:
            problems.append({
                'type': 'ARM_OVERBENDING',
                'confidence': 0.85,
            })

        # 3. 身体远离岩壁
        trunk_lean = angles.get('trunk_lean', 0)
        if trunk_lean > 15:
            problems.append({
                'type': 'BODY_AWAY_FROM_WALL',
                'confidence': 0.7,
            })

        # 4. 三点固定缺失
        support_parts = ['left_wrist', 'right_wrist', 'left_ankle', 'right_ankle']
        visible_supports = sum(1 for p in support_parts if lm[p]['visibility'] > 0.5)
        if visible_supports < 3:
            problems.append({
                'type': 'THREE_POINT_LOSS',
                'confidence': 0.75,
            })

        # 5. 发力不均匀
        left_arm_bent = positions.get('left_arm') == 'bent'
        right_arm_bent = positions.get('right_arm') == 'bent'
        if left_arm_bent != right_arm_bent:
            # 一侧弯曲一侧伸直，可能发力不均
            problems.append({
                'type': 'UNEVEN_FORCE',
                'confidence': 0.6,
            })

        return problems

    def _generate_improvements(self, scores, sorted_problems) -> List[Dict]:
        """生成改进建议"""
        improvements = []

        # 根据分数最低的维度给出建议
        sorted_scores = sorted(scores.items(), key=lambda x: x[1])

        dimension_names = {
            'center_of_gravity': '重心控制',
            'footwork': '脚法',
            'handwork': '手法',
            'body_position': '身体姿态',
            'dynamic_movement': '动态动作',
            'efficiency': '动作效率',
        }

        # 针对分数最低的维度
        for dim, score in sorted_scores[:3]:
            if score < 70:
                improvements.append({
                    'dimension': dimension_names.get(dim, dim),
                    'current_score': score,
                    'target_score': min(100, score + 20),
                    'suggestion': self._get_dimension_suggestion(dim, score),
                })

        # 针对最常见的问题
        for ptype, info in sorted_problems[:3]:
            prob_info = self.PROBLEM_TYPES.get(ptype, {})
            if info['count'] > 0:
                improvements.append({
                    'problem': prob_info.get('name', ptype),
                    'frequency': f"{info['count']}次",
                    'suggestion': prob_info.get('suggestion', ''),
                })

        return improvements

    def _get_dimension_suggestion(self, dimension: str, score: float) -> str:
        """获取各维度的改进建议"""
        suggestions = {
            'center_of_gravity': '练习时注意降低臀部位置，让重心转移到脚上。可以尝试在低难度线路上专门练习重心控制。',
            'footwork': '多练习精准踩点，用脚尖而非脚掌踩点。可以做"安静攀岩"练习，要求脚落地不出声。',
            'handwork': '记住"直臂原则"，尽量伸直手臂利用骨骼支撑。只在需要发力时才弯曲手臂。',
            'body_position': '攀爬时保持身体贴近岩壁，注意肩膀和髋部的朝向。可以练习"贴壁攀爬"。',
            'dynamic_movement': '先掌握静态技术，再尝试动态动作。动态动作前先规划好出手时机和落点。',
            'efficiency': '减少多余动作，每个动作都要有目的。可以录下自己的攀爬视频，找出多余的动作。',
        }
        return suggestions.get(dimension, '继续练习，注意技术细节。')

    def _get_grade(self, score: float) -> str:
        """根据分数返回等级"""
        if score >= 90:
            return 'S'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        else:
            return 'D'
