# -*- coding: utf-8 -*-
"""
用户画像路由
"""
from flask import Blueprint, request

from ..services.profile_service import (
    get_or_create_default_user,
    parse_profile_with_llm,
    save_profile,
    get_profile,
    update_profile_partial,
)
from ..utils.response import ok, fail

bp = Blueprint("profile", __name__)


def _current_user_id() -> int:
    """单用户场景：取/建演示用户"""
    return get_or_create_default_user().id


@bp.get("")
def get_current_profile():
    """获取当前用户画像"""
    uid = _current_user_id()
    data = get_profile(uid)
    return ok(data or {})


@bp.post("/parse")
def parse_profile():
    """调用大模型解析用户自述并保存"""
    payload = request.get_json(silent=True) or {}
    raw_text = (payload.get("raw_text") or "").strip()
    if not raw_text:
        return fail("raw_text 不能为空", code=400)
    uid = _current_user_id()
    try:
        parsed = parse_profile_with_llm(raw_text)
    except Exception as e:
        return fail(f"大模型解析失败: {e}", code=500)
    save_profile(uid, raw_text, parsed)
    return ok({"parsed": parsed, "profile": get_profile(uid)})


@bp.put("")
def update_profile():
    """前端手动调整画像（局部更新）"""
    payload = request.get_json(silent=True) or {}
    uid = _current_user_id()
    update_profile_partial(uid, payload)
    return ok(get_profile(uid))
