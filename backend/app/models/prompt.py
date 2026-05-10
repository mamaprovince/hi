# -*- coding: utf-8 -*-
"""
Prompt 模板与大模型调用日志
"""
from datetime import datetime
from ..extensions import db


class PromptTemplate(db.Model):
    """Prompt 模板表"""
    __tablename__ = "prompt_templates"

    id = db.Column(db.BigInteger, primary_key=True)
    code = db.Column(db.String(64), nullable=False)
    name = db.Column(db.String(128), nullable=False)
    version = db.Column(db.String(32), nullable=False, default="v1")
    system_prompt = db.Column(db.Text)
    user_prompt = db.Column(db.Text)
    description = db.Column(db.String(255))
    is_active = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("code", "version", name="uk_prompt_code_ver"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "version": self.version,
            "system_prompt": self.system_prompt,
            "user_prompt": self.user_prompt,
            "description": self.description,
            "is_active": int(self.is_active or 0),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class LLMLog(db.Model):
    """大模型调用日志"""
    __tablename__ = "llm_logs"

    id = db.Column(db.BigInteger, primary_key=True)
    scene = db.Column(db.String(64), nullable=False, index=True)
    model = db.Column(db.String(64))
    provider = db.Column(db.String(64))
    prompt = db.Column(db.Text)
    response = db.Column(db.Text)
    tokens_input = db.Column(db.Integer)
    tokens_output = db.Column(db.Integer)
    latency_ms = db.Column(db.Integer)
    status = db.Column(db.String(16), default="success")
    error_msg = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "scene": self.scene,
            "model": self.model,
            "provider": self.provider,
            "tokens_input": self.tokens_input,
            "tokens_output": self.tokens_output,
            "latency_ms": self.latency_ms,
            "status": self.status,
            "error_msg": self.error_msg,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
