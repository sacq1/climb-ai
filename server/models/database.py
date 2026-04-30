from datetime import datetime
from app import db


class AnalysisRecord(db.Model):
    """分析记录表"""
    __tablename__ = 'analysis_records'

    id = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.String(36), index=True)
    type = db.Column(db.String(20))  # 'single_frame' or 'video'
    total_score = db.Column(db.Float)
    scores_json = db.Column(db.Text)  # JSON格式的各维度分数
    problems_json = db.Column(db.Text)  # JSON格式的问题列表
    video_info_json = db.Column(db.Text)  # 视频信息
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'total_score': self.total_score,
            'scores': json.loads(self.scores_json) if self.scores_json else {},
            'problems': json.loads(self.problems_json) if self.problems_json else [],
            'video_info': json.loads(self.video_info_json) if self.video_info_json else None,
            'created_at': self.created_at.isoformat(),
        }


class UserProfile(db.Model):
    """用户档案表"""
    __tablename__ = 'user_profiles'

    id = db.Column(db.String(36), primary_key=True)
    openid = db.Column(db.String(64), unique=True, index=True)
    nickname = db.Column(db.String(64))
    avatar_url = db.Column(db.String(256))
    level = db.Column(db.String(20))  # 攀岩水平：beginner/intermediate/advanced
    total_analyses = db.Column(db.Integer, default=0)
    best_score = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'nickname': self.nickname,
            'avatar_url': self.avatar_url,
            'level': self.level,
            'total_analyses': self.total_analyses,
            'best_score': self.best_score,
        }
