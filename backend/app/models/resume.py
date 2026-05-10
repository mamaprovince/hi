# -*- coding: utf-8 -*-
"""
简历模型
"""
from datetime import datetime
from ..extensions import db


class Resume(db.Model):
    """简历生成记录"""
    __tablename__ = "resumes"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    job_id = db.Column(db.BigInteger, index=True)  # 可空：通用简历
    title = db.Column(db.String(255))
    content_json = db.Column(db.Text)              # LLM 生成的结构化内容
    file_path = db.Column(db.String(512))          # 导出 Word 相对路径
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "title": self.title,
            "content_json": self.content_json,
            "file_path": self.file_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
