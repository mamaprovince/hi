# -*- coding: utf-8 -*-
"""
简历生成服务
"""
import json
import logging
import os
from typing import Any, Dict, Optional

from flask import current_app

from ..extensions import db
from ..models import Job, Resume
from ..utils.text import safe_truncate
from ..utils.word_export import export_resume_to_word
from .llm_service import get_llm_service
from .profile_service import get_profile

logger = logging.getLogger(__name__)


def generate_resume(user_id: int, job_id: Optional[int] = None) -> Resume:
    """
    根据用户画像 + 目标岗位生成简历内容并导出 Word
    job_id 为空时生成通用简历
    """
    profile = get_profile(user_id)
    if not profile:
        raise ValueError("用户画像不存在，请先创建画像")

    job_dict: Dict[str, Any] = {}
    if job_id:
        job = Job.query.get(job_id)
        if not job:
            raise ValueError("目标岗位不存在")
        job_dict = job.to_dict(with_detail=True)

    # 构造给 LLM 的输入（瘦身）
    profile_lite = {
        "summary": profile.get("summary"),
        "target_position": profile.get("target_position"),
        "target_industry": profile.get("target_industry"),
        "target_city": profile.get("target_city"),
        "expected_salary": profile.get("expected_salary"),
        "job_type": profile.get("job_type"),
        "educations": profile.get("educations"),
        "work_experiences": profile.get("work_experiences"),
        "project_experiences": profile.get("project_experiences"),
        "skills": profile.get("skills"),
    }
    job_lite = {
        "title": job_dict.get("title"),
        "company": job_dict.get("company"),
        "city": job_dict.get("city"),
        "industry": job_dict.get("industry"),
        "skills": job_dict.get("skills"),
        "keywords": job_dict.get("keywords"),
        "responsibilities": job_dict.get("responsibilities"),
        "requirements": job_dict.get("requirements"),
    } if job_dict else {"title": "通用岗位"}

    profile_json = safe_truncate(json.dumps(profile_lite, ensure_ascii=False), 6000)
    job_json = safe_truncate(json.dumps(job_lite, ensure_ascii=False), 3000)

    # 调用 LLM 生成结构化内容
    content = get_llm_service().generate_resume(profile_json, job_json)
    if not isinstance(content, dict):
        raise ValueError("LLM 返回结构异常")

    # 联系人信息兜底
    if not content.get("contact"):
        # 从 user 表回填
        from ..models import User
        u = User.query.get(user_id)
        if u:
            content["contact"] = {
                "phone": u.phone, "email": u.email, "city": profile.get("target_city")
            }

    # 导出 Word
    export_dir = current_app.config["EXPORT_DIR"]
    file_abs = export_resume_to_word(content, export_dir)
    file_rel = os.path.relpath(file_abs, export_dir).replace("\\", "/")

    title = content.get("name") or "求职者"
    if job_dict:
        title = f"{title}-{job_dict.get('title')}-{job_dict.get('company') or ''}".strip("-")

    resume = Resume(
        user_id=user_id,
        job_id=job_id,
        title=title,
        content_json=json.dumps(content, ensure_ascii=False),
        file_path=file_rel,
    )
    db.session.add(resume)
    db.session.commit()
    return resume


def list_resumes(user_id: int, limit: int = 50):
    """简历历史"""
    rows = (Resume.query
            .filter_by(user_id=user_id)
            .order_by(Resume.id.desc())
            .limit(limit).all())
    return [r.to_dict() for r in rows]


def get_resume_file_path(resume_id: int) -> Optional[str]:
    """根据简历 ID 取出绝对文件路径"""
    r = Resume.query.get(resume_id)
    if not r or not r.file_path:
        return None
    abs_path = os.path.join(current_app.config["EXPORT_DIR"], r.file_path)
    return abs_path if os.path.exists(abs_path) else None
