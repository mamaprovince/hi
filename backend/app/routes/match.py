# -*- coding: utf-8 -*-
"""
岗位匹配路由
"""
from flask import Blueprint, request

from ..services.match_service import run_match, list_match_history
from ..services.profile_service import get_or_create_default_user
from ..utils.response import ok, fail

bp = Blueprint("match", __name__)


@bp.post("/run")
def trigger_match():
    """
    执行匹配
    body: {
      "top_k": 10,
      "use_llm_rerank": true,
      "keyword": "",
      "city": ""
    }
    """
    payload = request.get_json(silent=True) or {}
    uid = get_or_create_default_user().id
    try:
        result = run_match(
            user_id=uid,
            top_k=int(payload.get("top_k", 10) or 10),
            use_llm_rerank=bool(payload.get("use_llm_rerank", True)),
            keyword=(payload.get("keyword") or "").strip(),
            city=(payload.get("city") or "").strip(),
        )
        return ok(result)
    except ValueError as e:
        return fail(str(e), code=400)
    except Exception as e:
        return fail(f"匹配执行失败: {e}", code=500)


@bp.get("/history")
def history():
    """历史匹配批次"""
    uid = get_or_create_default_user().id
    return ok(list_match_history(uid))
