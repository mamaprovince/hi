# -*- coding: utf-8 -*-
"""
用户画像服务
"""
import json
import logging
from typing import Any, Dict, List, Optional

from ..extensions import db
from ..models import (
    User, UserProfile, Education, WorkExperience,
    ProjectExperience, UserSkill,
)
from .llm_service import get_llm_service

logger = logging.getLogger(__name__)


def get_or_create_default_user() -> User:
    """获取默认演示用户（系统单用户场景使用）"""
    user = User.query.filter_by(username="demo").first()
    if not user:
        user = User(
            id=1, username="demo",
            display_name="演示用户",
            email="demo@example.com",
        )
        db.session.add(user)
        db.session.commit()
    return user


def parse_profile_with_llm(raw_text: str) -> Dict[str, Any]:
    """调用大模型从自然语言抽取结构化画像"""
    if not raw_text or not raw_text.strip():
        raise ValueError("用户输入文本不能为空")
    svc = get_llm_service()
    parsed = svc.extract_user_profile(raw_text)
    if not isinstance(parsed, dict):
        raise ValueError("LLM 返回结构异常，期望对象")
    return parsed


def save_profile(user_id: int, raw_text: str, parsed: Dict[str, Any]) -> UserProfile:
    """保存或更新用户画像（含子表覆盖更新）"""
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = UserProfile(user_id=user_id)
        db.session.add(profile)

    profile.raw_text = raw_text
    profile.summary = parsed.get("summary")
    profile.target_position = parsed.get("target_position")
    profile.target_industry = parsed.get("target_industry")
    profile.target_city = parsed.get("target_city")
    profile.expected_salary = parsed.get("expected_salary")
    profile.job_type = parsed.get("job_type")
    profile.parsed_json = json.dumps(parsed, ensure_ascii=False)

    # 重写子表（先删后插）
    Education.query.filter_by(user_id=user_id).delete()
    WorkExperience.query.filter_by(user_id=user_id).delete()
    ProjectExperience.query.filter_by(user_id=user_id).delete()
    UserSkill.query.filter_by(user_id=user_id).delete()

    for edu in (parsed.get("educations") or []):
        if not _has_any(edu):
            continue
        db.session.add(Education(
            user_id=user_id,
            school=edu.get("school"),
            degree=edu.get("degree"),
            major=edu.get("major"),
            start_date=edu.get("start_date"),
            end_date=edu.get("end_date"),
            description=edu.get("description"),
        ))
    for w in (parsed.get("work_experiences") or []):
        if not _has_any(w):
            continue
        db.session.add(WorkExperience(
            user_id=user_id,
            company=w.get("company"),
            position=w.get("position"),
            start_date=w.get("start_date"),
            end_date=w.get("end_date"),
            description=w.get("description"),
            achievements=_join_text(w.get("achievements")),
        ))
    for p in (parsed.get("project_experiences") or []):
        if not _has_any(p):
            continue
        db.session.add(ProjectExperience(
            user_id=user_id,
            name=p.get("name"),
            role=p.get("role"),
            start_date=p.get("start_date"),
            end_date=p.get("end_date"),
            tech_stack=p.get("tech_stack"),
            description=p.get("description"),
            achievements=_join_text(p.get("achievements")),
        ))
    for s in (parsed.get("skills") or []):
        if isinstance(s, str):
            if not s.strip():
                continue
            db.session.add(UserSkill(user_id=user_id, name=s.strip()))
        elif isinstance(s, dict) and s.get("name"):
            db.session.add(UserSkill(
                user_id=user_id,
                name=s.get("name"),
                level=s.get("level"),
                category=s.get("category"),
            ))

    db.session.commit()
    return profile


def get_profile(user_id: int) -> Optional[Dict[str, Any]]:
    """读取完整画像"""
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        return None
    educations = [e.to_dict() for e in Education.query.filter_by(user_id=user_id).all()]
    works = [w.to_dict() for w in WorkExperience.query.filter_by(user_id=user_id).all()]
    projects = [p.to_dict() for p in ProjectExperience.query.filter_by(user_id=user_id).all()]
    skills = [s.to_dict() for s in UserSkill.query.filter_by(user_id=user_id).all()]
    base = profile.to_dict()
    base.update({
        "educations": educations,
        "work_experiences": works,
        "project_experiences": projects,
        "skills": skills,
    })
    return base


def update_profile_partial(user_id: int, payload: Dict[str, Any]) -> UserProfile:
    """前端手动调整画像（局部更新主表 + 子表整体覆盖）"""
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = UserProfile(user_id=user_id)
        db.session.add(profile)

    for f in ("summary", "target_position", "target_industry",
              "target_city", "expected_salary", "job_type", "raw_text"):
        if f in payload:
            setattr(profile, f, payload.get(f))

    if "educations" in payload:
        Education.query.filter_by(user_id=user_id).delete()
        for edu in payload["educations"] or []:
            if _has_any(edu):
                db.session.add(Education(user_id=user_id, **_pick(edu, [
                    "school", "degree", "major", "start_date", "end_date", "description"
                ])))
    if "work_experiences" in payload:
        WorkExperience.query.filter_by(user_id=user_id).delete()
        for w in payload["work_experiences"] or []:
            if _has_any(w):
                w2 = _pick(w, ["company", "position", "start_date", "end_date", "description", "achievements"])
                if isinstance(w2.get("achievements"), list):
                    w2["achievements"] = _join_text(w2["achievements"])
                db.session.add(WorkExperience(user_id=user_id, **w2))
    if "project_experiences" in payload:
        ProjectExperience.query.filter_by(user_id=user_id).delete()
        for p in payload["project_experiences"] or []:
            if _has_any(p):
                p2 = _pick(p, ["name", "role", "start_date", "end_date", "tech_stack", "description", "achievements"])
                if isinstance(p2.get("achievements"), list):
                    p2["achievements"] = _join_text(p2["achievements"])
                db.session.add(ProjectExperience(user_id=user_id, **p2))
    if "skills" in payload:
        UserSkill.query.filter_by(user_id=user_id).delete()
        for s in payload["skills"] or []:
            if isinstance(s, str) and s.strip():
                db.session.add(UserSkill(user_id=user_id, name=s.strip()))
            elif isinstance(s, dict) and s.get("name"):
                db.session.add(UserSkill(user_id=user_id, **_pick(s, ["name", "level", "category"])))

    # 同步 parsed_json
    full = get_profile(user_id) or {}
    profile.parsed_json = json.dumps(full, ensure_ascii=False)

    db.session.commit()
    return profile


# ---------- 内部工具 ----------

def _has_any(d: Any) -> bool:
    """字典是否至少有一个非空字段"""
    if not isinstance(d, dict):
        return False
    for v in d.values():
        if v not in (None, "", [], {}):
            return True
    return False


def _pick(d: Dict[str, Any], keys: List[str]) -> Dict[str, Any]:
    return {k: d.get(k) for k in keys if k in d}


def _join_text(v: Any) -> Optional[str]:
    """list -> 换行字符串；str 原样返回"""
    if v is None:
        return None
    if isinstance(v, list):
        return "\n".join(str(x) for x in v if x is not None and str(x).strip())
    return str(v)
