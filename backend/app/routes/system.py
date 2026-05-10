# -*- coding: utf-8 -*-
"""
系统/状态路由
"""
from flask import Blueprint, current_app

from ..extensions import db
from ..models import Job, MatchResult, Resume, LLMLog, PromptTemplate
from ..services.profile_service import get_or_create_default_user
from ..utils.response import ok

bp = Blueprint("system", __name__)


@bp.get("/info")
def info():
    """系统信息（前端展示头部状态）"""
    cfg = current_app.config
    return ok({
        "llm": {
            "provider": cfg.get("LLM_PROVIDER"),
            "base_url": cfg.get("LLM_BASE_URL"),
            "model": cfg.get("LLM_MODEL"),
            "configured": bool(cfg.get("LLM_API_KEY")),
        },
        "version": "1.0.0",
    })


@bp.get("/stats")
def stats():
    """仪表盘聚合数据"""
    uid = get_or_create_default_user().id
    from ..models import UserProfile
    profile = UserProfile.query.filter_by(user_id=uid).first()
    return ok({
        "has_profile": bool(profile),
        "job_total": Job.query.count(),
        "match_total": MatchResult.query.filter_by(user_id=uid).count(),
        "resume_total": Resume.query.filter_by(user_id=uid).count(),
        "llm_call_total": LLMLog.query.count(),
        "prompt_total": PromptTemplate.query.count(),
    })
