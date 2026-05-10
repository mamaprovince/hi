# -*- coding: utf-8 -*-
"""
岗位模型
"""
from datetime import datetime
from ..extensions import db


class Job(db.Model):
    """岗位主表"""
    __tablename__ = "jobs"

    id = db.Column(db.BigInteger, primary_key=True)
    source = db.Column(db.String(64))           # 来源平台
    external_id = db.Column(db.String(128))     # 平台原始 ID
    title = db.Column(db.String(255), nullable=False, index=True)
    company = db.Column(db.String(128))
    city = db.Column(db.String(64), index=True)
    salary = db.Column(db.String(64))           # 原始字符串
    salary_min = db.Column(db.Integer)          # 月薪下限(k)
    salary_max = db.Column(db.Integer)          # 月薪上限(k)
    experience = db.Column(db.String(64))
    degree = db.Column(db.String(32))
    industry = db.Column(db.String(128), index=True)
    job_type = db.Column(db.String(32))
    description = db.Column(db.Text)
    responsibilities = db.Column(db.Text)
    requirements = db.Column(db.Text)
    keywords = db.Column(db.String(512))        # 逗号分隔
    skills = db.Column(db.String(512))          # 逗号分隔
    parsed_json = db.Column(db.Text)
    url = db.Column(db.String(512))
    posted_at = db.Column(db.String(32))
    status = db.Column(db.String(16), default="active")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self, with_detail: bool = False) -> dict:
        """转字典；with_detail 控制是否返回长文本字段"""
        base = {
            "id": self.id,
            "source": self.source,
            "title": self.title,
            "company": self.company,
            "city": self.city,
            "salary": self.salary,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "experience": self.experience,
            "degree": self.degree,
            "industry": self.industry,
            "job_type": self.job_type,
            "keywords": self.keywords,
            "skills": self.skills,
            "url": self.url,
            "posted_at": self.posted_at,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if with_detail:
            base.update({
                "description": self.description,
                "responsibilities": self.responsibilities,
                "requirements": self.requirements,
                "parsed_json": self.parsed_json,
            })
        return base
