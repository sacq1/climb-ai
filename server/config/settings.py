import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'climb-ai-dev-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 'sqlite:///climb_ai.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')

    # MediaPipe 配置
    POSE_MODEL_COMPLEXITY = 1  # 0=lite, 1=full, 2=heavy
    MIN_DETECTION_CONFIDENCE = 0.5
    MIN_TRACKING_CONFIDENCE = 0.5

    # 分析配置
    ANALYSIS_FRAME_INTERVAL = 5  # 每5帧分析一次
    MIN_FRAMES_FOR_ANALYSIS = 10  # 最少分析帧数
