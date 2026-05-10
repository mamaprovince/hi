# -*- coding: utf-8 -*-
"""
Prompt 模板与 LLM 日志路由
"""
from flask import Blueprint, request

from ..extensions import db
from ..models import PromptTemplate, LLMLog
from ..prompts import PROMPTS
from ..utils.response import ok, fail

bp = Blueprint("prompt", __name__)


@bp.get("")
def list_prompts():
    """全部 Prompt 模板（含历史版本）"""
    rows = PromptTemplate.query.order_by(PromptTemplate.code, PromptTemplate.version).all()
    return ok([r.to_dict() for r in rows])


@bp.get("/defaults")
def default_prompts():
    """系统内置默认 Prompt（用于前端展示/还原）"""
    return ok(PROMPTS)


@bp.put("/<int:prompt_id>")
def update_prompt(prompt_id: int):
    """更新某个 Prompt"""
    payload = request.get_json(silent=True) or {}
    tpl = PromptTemplate.query.get(prompt_id)
    if not tpl:
        return fail("Prompt 不存在", code=404)
    for f in ("name", "system_prompt", "user_prompt", "description"):
        if f in payload:
            setattr(tpl, f, payload[f])
    if "is_active" in payload:
        tpl.is_active = 1 if payload["is_active"] else 0
    db.session.commit()
    return ok(tpl.to_dict())


@bp.post("")
def create_prompt():
    """新增 Prompt 版本（用于做 Prompt 消融实验）"""
    payload = request.get_json(silent=True) or {}
    code = (payload.get("code") or "").strip()
    version = (payload.get("version") or "").strip()
    if not code or not version:
        return fail("code / version 不能为空", code=400)
    if PromptTemplate.query.filter_by(code=code, version=version).first():
        return fail("该编码 + 版本已存在", code=400)
    tpl = PromptTemplate(
        code=code,
        version=version,
        name=payload.get("name") or f"{code}-{version}",
        system_prompt=payload.get("system_prompt") or "",
        user_prompt=payload.get("user_prompt") or "",
        description=payload.get("description") or "",
        is_active=1 if payload.get("is_active", 1) else 0,
    )
    db.session.add(tpl)
    db.session.commit()
    return ok(tpl.to_dict())


@bp.post("/<int:prompt_id>/activate")
def activate_prompt(prompt_id: int):
    """激活该 Prompt（同 code 下其他版本会被关闭）"""
    tpl = PromptTemplate.query.get(prompt_id)
    if not tpl:
        return fail("Prompt 不存在", code=404)
    others = PromptTemplate.query.filter(
        PromptTemplate.code == tpl.code, PromptTemplate.id != tpl.id
    ).all()
    for o in others:
        o.is_active = 0
    tpl.is_active = 1
    db.session.commit()
    return ok(tpl.to_dict())


@bp.get("/logs")
def llm_logs():
    """大模型调用日志（最近 100 条）"""
    rows = LLMLog.query.order_by(LLMLog.id.desc()).limit(100).all()
    return ok([r.to_dict() for r in rows])
