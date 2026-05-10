# -*- coding: utf-8 -*-
"""
匹配结果模型
"""
from datetime import datetime
from ..extensions import db


class MatchResult(db.Model):
    """岗位匹配结果"""
    __tablename__ = "match_results"

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    job_id = db.Column(db.BigInteger, nullable=False, index=True)
    match_round = db.Column(db.String(64), index=True)  # 匹配批次

    rule_score = db.Column(db.Numeric(6, 2))     # 规则评分
    llm_score = db.Column(db.Numeric(6, 2))      # LLM 重排评分
    final_score = db.Column(db.Numeric(6, 2))    # 最终评分

    skill_score = db.Column(db.Numeric(6, 2))
    experience_score = db.Column(db.Numeric(6, 2))
    degree_score = db.Column(db.Numeric(6, 2))
    intent_score = db.Column(db.Numeric(6, 2))
    keyword_score = db.Column(db.Numeric(6, 2))

    reason = db.Column(db.Text)
    gaps = db.Column(db.Text)
    tips = db.Column(db.Text)
    rank = db.Column(db.Integer)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        def _fnum(v):
            return float(v) if v is not None else None
        return {
            "id": self.id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "match_round": self.match_round,
            "rule_score": _fnum(self.rule_score),
            "llm_score": _fnum(self.llm_score),
            "final_score": _fnum(self.final_score),
            "skill_score": _fnum(self.skill_score),
            "experience_score": _fnum(self.experience_score),
            "degree_score": _fnum(self.degree_score),
            "intent_score": _fnum(self.intent_score),
            "keyword_score": _fnum(self.keyword_score),
            "reason": self.reason,
            "gaps": self.gaps,
            "tips": self.tips,
            "rank": self.rank,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
