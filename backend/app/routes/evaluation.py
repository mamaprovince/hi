# -*- coding: utf-8 -*-
"""
实验评估路由
"""
from flask import Blueprint, request

from ..services.evaluation_service import (
    add_case, list_cases, list_runs, list_results,
    run_evaluation, seed_sample_cases,
)
from ..utils.response import ok, fail

bp = Blueprint("evaluation", __name__)


@bp.get("/cases")
def cases():
    scene = request.args.get("scene")
    return ok(list_cases(scene))


@bp.post("/cases")
def create_case():
    payload = request.get_json(silent=True) or {}
    scene = payload.get("scene")
    name = payload.get("name")
    if not scene or not name:
        return fail("scene/name 不能为空", code=400)
    c = add_case(
        scene=scene, name=name,
        input_json=payload.get("input_json"),
        expected_json=payload.get("expected_json"),
        tags=payload.get("tags") or "",
    )
    return ok(c.to_dict())


@bp.post("/cases/seed")
def seed_cases():
    """植入内置样本"""
    inserted = seed_sample_cases()
    return ok({"inserted": inserted})


@bp.get("/runs")
def runs():
    scene = request.args.get("scene")
    return ok(list_runs(scene))


@bp.get("/runs/<int:run_id>/results")
def run_results(run_id: int):
    return ok(list_results(run_id))


@bp.post("/run")
def run_eval():
    """
    执行评估
    body: {
      "scene": "profile_extract",
      "name": "实验名",
      "prompt_code": "profile_extract",   // 可选
      "prompt_version": "v1"               // 可选
    }
    """
    payload = request.get_json(silent=True) or {}
    scene = payload.get("scene")
    name = payload.get("name") or f"{scene}-实验"
    if not scene:
        return fail("scene 不能为空", code=400)
    try:
        run = run_evaluation(
            scene=scene,
            name=name,
            prompt_code=payload.get("prompt_code"),
            prompt_version=payload.get("prompt_version"),
        )
        return ok(run.to_dict())
    except ValueError as e:
        return fail(str(e), code=400)
    except Exception as e:
        return fail(f"评估执行失败: {e}", code=500)
