# -*- coding: utf-8 -*-
"""
实验评估相关模型
"""
from datetime import datetime
from ..extensions import db


class EvaluationCase(db.Model):
    """评估测试集样本"""
    __tablename__ = "evaluation_cases"

    id = db.Column(db.BigInteger, primary_key=True)
    scene = db.Column(db.String(64), nullable=False, index=True)
    name = db.Column(db.String(128), nullable=False)
    input_json = db.Column(db.Text)
    expected_json = db.Column(db.Text)
    tags = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "scene": self.scene,
            "name": self.name,
            "input_json": self.input_json,
            "expected_json": self.expected_json,
            "tags": self.tags,
        }


class EvaluationRun(db.Model):
    """一次实验运行记录"""
    __tablename__ = "evaluation_runs"

    id = db.Column(db.BigInteger, primary_key=True)
    scene = db.Column(db.String(64), nullable=False, index=True)
    name = db.Column(db.String(128), nullable=False)
    prompt_code = db.Column(db.String(64))
    prompt_version = db.Column(db.String(32))
    model = db.Column(db.String(64))
    total_cases = db.Column(db.Integer)
    passed_cases = db.Column(db.Integer)
    accuracy = db.Column(db.Numeric(6, 2))
    avg_latency = db.Column(db.Integer)
    extra_metrics = db.Column(db.Text)   # JSON 字符串
    status = db.Column(db.String(16), default="finished")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "scene": self.scene,
            "name": self.name,
            "prompt_code": self.prompt_code,
            "prompt_version": self.prompt_version,
            "model": self.model,
            "total_cases": self.total_cases,
            "passed_cases": self.passed_cases,
            "accuracy": float(self.accuracy) if self.accuracy is not None else None,
            "avg_latency": self.avg_latency,
            "extra_metrics": self.extra_metrics,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EvaluationResult(db.Model):
    """评估结果明细"""
    __tablename__ = "evaluation_results"

    id = db.Column(db.BigInteger, primary_key=True)
    run_id = db.Column(db.BigInteger, nullable=False, index=True)
    case_id = db.Column(db.BigInteger, nullable=False, index=True)
    output_json = db.Column(db.Text)
    passed = db.Column(db.SmallInteger)
    score = db.Column(db.Numeric(6, 2))
    latency_ms = db.Column(db.Integer)
    diff = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "run_id": self.run_id,
            "case_id": self.case_id,
            "output_json": self.output_json,
            "passed": int(self.passed) if self.passed is not None else None,
            "score": float(self.score) if self.score is not None else None,
            "latency_ms": self.latency_ms,
            "diff": self.diff,
        }
