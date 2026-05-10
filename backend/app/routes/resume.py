# -*- coding: utf-8 -*-
"""
简历生成与下载路由
"""
import os
from flask import Blueprint, request, send_file

from ..services.profile_service import get_or_create_default_user
from ..services.resume_service import generate_resume, list_resumes, get_resume_file_path
from ..utils.response import ok, fail

bp = Blueprint("resume", __name__)


@bp.post("/generate")
def trigger_generate():
    """
    生成简历
    body: { "job_id": 1 }   # 可空表示通用简历
    """
    payload = request.get_json(silent=True) or {}
    uid = get_or_create_default_user().id
    job_id = payload.get("job_id")
    try:
        resume = generate_resume(uid, int(job_id) if job_id else None)
        return ok(resume.to_dict())
    except ValueError as e:
        return fail(str(e), code=400)
    except Exception as e:
        return fail(f"简历生成失败: {e}", code=500)


@bp.get("")
def list_all_resumes():
    """简历历史"""
    uid = get_or_create_default_user().id
    return ok(list_resumes(uid))


@bp.get("/<int:resume_id>/download")
def download_resume(resume_id: int):
    """下载 Word 简历"""
    path = get_resume_file_path(resume_id)
    if not path or not os.path.exists(path):
        return fail("简历文件不存在或已删除", code=404)
    return send_file(
        path,
        as_attachment=True,
        download_name=os.path.basename(path),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
