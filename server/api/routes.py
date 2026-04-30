import base64
import io
import time
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
import numpy as np
import cv2
from PIL import Image

from services.pose_estimator import PoseEstimator
from services.technique_analyzer import TechniqueAnalyzer

api_bp = Blueprint('api', __name__)

# 全局服务实例
pose_estimator = PoseEstimator()
technique_analyzer = TechniqueAnalyzer()

# 内存存储（生产环境应使用数据库）
analysis_records = []


@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})


@api_bp.route('/analyze/image', methods=['POST'])
def analyze_image():
    """
    分析单张图片

    请求格式：
    - multipart/form-data: file字段上传图片
    - JSON: base64字段传入base64编码的图片
    """
    try:
        image = None

        # 处理文件上传
        if 'file' in request.files:
            file = request.files['file']
            if file:
                file_bytes = file.read()
                nparr = np.frombuffer(file_bytes, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # 处理base64
        elif request.is_json and 'base64' in request.json:
            b64_str = request.json['base64']
            # 移除可能的data:image前缀
            if ',' in b64_str:
                b64_str = b64_str.split(',')[1]
            image_bytes = base64.b64decode(b64_str)
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({'error': '未提供有效图片'}), 400

        # 姿态估计
        landmarks = pose_estimator.estimate_from_image(image)

        if landmarks is None:
            return jsonify({
                'success': False,
                'message': '未检测到人体姿态，请确保全身在画面中',
            })

        # 技术分析
        analysis = technique_analyzer.analyze_frame(landmarks)

        # 生成骨骼可视化图片
        annotated_image = pose_estimator.draw_landmarks(image, landmarks)
        _, buffer = cv2.imencode('.jpg', annotated_image)
        annotated_b64 = base64.b64encode(buffer).decode('utf-8')

        # 保存记录
        record_id = str(uuid.uuid4())[:8]
        record = {
            'id': record_id,
            'timestamp': datetime.now().isoformat(),
            'type': 'single_frame',
            'analysis': analysis,
        }
        analysis_records.append(record)

        return jsonify({
            'success': True,
            'data': {
                'id': record_id,
                'analysis': analysis,
                'annotated_image': f'data:image/jpeg;base64,{annotated_b64}',
            }
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/analyze/video', methods=['POST'])
def analyze_video():
    """
    分析视频（帧序列）

    请求格式：multipart/form-data
    - file: 视频文件
    - interval: 帧间隔（可选，默认5）
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': '未提供视频文件'}), 400

        file = request.files['file']
        interval = int(request.form.get('interval', 5))

        # 保存临时文件
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        try:
            # 读取视频
            cap = cv2.VideoCapture(tmp_path)
            if not cap.isOpened():
                return jsonify({'error': '无法打开视频文件'}), 400

            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0

            # 按间隔提取帧并分析
            frames_data = []
            frame_idx = 0
            sample_frames = []

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_idx % interval == 0:
                    landmarks = pose_estimator.estimate_from_image(frame)
                    if landmarks:
                        analysis = technique_analyzer.analyze_frame(landmarks)
                        frames_data.append(analysis)

                        # 保留关键帧用于展示
                        if len(sample_frames) < 5:
                            annotated = pose_estimator.draw_landmarks(frame, landmarks)
                            _, buffer = cv2.imencode('.jpg', annotated)
                            sample_frames.append(
                                base64.b64encode(buffer).decode('utf-8')
                            )

                frame_idx += 1

            cap.release()

            # 综合分析
            if not frames_data:
                return jsonify({
                    'success': False,
                    'message': '视频中未检测到人体姿态',
                })

            summary = technique_analyzer.analyze_sequence(frames_data)

            # 保存记录
            record_id = str(uuid.uuid4())[:8]
            record = {
                'id': record_id,
                'timestamp': datetime.now().isoformat(),
                'type': 'video',
                'video_info': {
                    'fps': fps,
                    'total_frames': total_frames,
                    'duration': round(duration, 2),
                    'analyzed_frames': len(frames_data),
                },
                'summary': summary,
            }
            analysis_records.append(record)

            return jsonify({
                'success': True,
                'data': {
                    'id': record_id,
                    'video_info': record['video_info'],
                    'summary': summary,
                    'sample_frames': [f'data:image/jpeg;base64,{f}' for f in sample_frames],
                }
            })

        finally:
            os.unlink(tmp_path)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/analyze/realtime', methods=['POST'])
def analyze_realtime():
    """
    实时分析（单帧快速分析）

    请求格式：JSON
    - base64: 图片base64编码
    - frame_id: 帧序号（可选）
    """
    try:
        data = request.json
        if not data or 'base64' not in data:
            return jsonify({'error': '未提供图片数据'}), 400

        b64_str = data['base64']
        if ',' in b64_str:
            b64_str = b64_str.split(',')[1]

        image_bytes = base64.b64decode(b64_str)
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({'error': '无法解码图片'}), 400

        # 快速姿态估计
        landmarks = pose_estimator.estimate_from_image(image)

        if landmarks is None:
            return jsonify({
                'success': True,
                'detected': False,
                'message': '未检测到人体',
            })

        # 快速分析（单帧）
        analysis = technique_analyzer.analyze_frame(landmarks)

        return jsonify({
            'success': True,
            'detected': True,
            'data': {
                'score': analysis['total_score'],
                'scores': analysis['scores'],
                'problems_count': len(analysis['problems']),
                'frame_id': data.get('frame_id', 0),
            }
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/records', methods=['GET'])
def get_records():
    """获取分析记录列表"""
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))

    start = (page - 1) * per_page
    end = start + per_page

    # 按时间倒序
    sorted_records = sorted(
        analysis_records,
        key=lambda x: x['timestamp'],
        reverse=True
    )

    return jsonify({
        'success': True,
        'data': {
            'records': sorted_records[start:end],
            'total': len(analysis_records),
            'page': page,
            'per_page': per_page,
        }
    })


@api_bp.route('/records/<record_id>', methods=['GET'])
def get_record(record_id):
    """获取单条分析记录"""
    for record in analysis_records:
        if record['id'] == record_id:
            return jsonify({'success': True, 'data': record})

    return jsonify({'error': '记录不存在'}), 404


@api_bp.route('/records/<record_id>', methods=['DELETE'])
def delete_record(record_id):
    """删除分析记录"""
    global analysis_records
    analysis_records = [r for r in analysis_records if r['id'] != record_id]
    return jsonify({'success': True, 'message': '已删除'})
