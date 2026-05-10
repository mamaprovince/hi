# -*- coding: utf-8 -*-
"""
用户与画像相关模型
"""
from datetime import datetime
from ..extensions import db


class User(db.Model):
    """用户表"""
    __tablename__ = "users"

    id = db.Column(db.BigInteger, primary_key=True)
    username = db.Column(db.String(64), nullable=False, unique=True)
    display_name = db.Column(db.String(64))
    email = db.Column(db.String(128))
    phone = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "display_name": self.display_name,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class UserProfile(db.Model):
    """用户求职画像主表"""
    __tablename__ = "user_profiles"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    raw_text = db.Column(db.Text)
    summary = db.Column(db.Text)
    target_position = db.Column(db.String(128))
    target_industry = db.Column(db.String(128))
    target_city = db.Column(db.String(64))
    expected_salary = db.Column(db.String(64))
    job_type = db.Column(db.String(32))
    parsed_json = db.Column(db.Text)  # LLM 抽取后的完整 JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "summary": self.summary,
            "target_position": self.target_position,
            "target_industry": self.target_industry,
            "target_city": self.target_city,
            "expected_salary": self.expected_salary,
            "job_type": self.job_type,
            "raw_text": self.raw_text,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Education(db.Model):
    """教育经历"""
    __tablename__ = "educations"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    school = db.Column(db.String(128))
    degree = db.Column(db.String(32))
    major = db.Column(db.String(128))
    start_date = db.Column(db.String(16))
    end_date = db.Column(db.String(16))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "school": self.school,
            "degree": self.degree,
            "major": self.major,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "description": self.description,
        }


class WorkExperience(db.Model):
    """实习/工作经历"""
    __tablename__ = "work_experiences"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    company = db.Column(db.String(128))
    position = db.Column(db.String(128))
    start_date = db.Column(db.String(16))
    end_date = db.Column(db.String(16))
    description = db.Column(db.Text)
    achievements = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "company": self.company,
            "position": self.position,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "description": self.description,
            "achievements": self.achievements,
        }


class ProjectExperience(db.Model):
    """项目经历"""
    __tablename__ = "project_experiences"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    name = db.Column(db.String(128))
    role = db.Column(db.String(128))
    start_date = db.Column(db.String(16))
    end_date = db.Column(db.String(16))
    tech_stack = db.Column(db.String(255))
    description = db.Column(db.Text)
    achievements = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "tech_stack": self.tech_stack,
            "description": self.description,
            "achievements": self.achievements,
        }


class UserSkill(db.Model):
    """用户技能"""
    __tablename__ = "user_skills"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    name = db.Column(db.String(64), nullable=False)
    level = db.Column(db.String(32))
    category = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "level": self.level,
            "category": self.category,
        }
