# -*- coding: utf-8 -*-
"""
实验评估服务
支撑论文中的 Prompt 消融、指标对比、效率评估等控制变量实验
"""
import json
import time
import logging
from typing import Any, Dict, List, Optional

from ..extensions import db
from ..models import (
    EvaluationCase, EvaluationRun, EvaluationResult,
    PromptTemplate,
)
from ..utils.json_parse import safe_extract_json
from .llm_service import get_llm_service

logger = logging.getLogger(__name__)


def add_case(scene: str, name: str, input_json: Any,
             expected_json: Any, tags: str = "") -> EvaluationCase:
    """新增评估样本"""
    c = EvaluationCase(
        scene=scene, name=name,
        input_json=json.dumps(input_json, ensure_ascii=False) if not isinstance(input_json, str) else input_json,
        expected_json=json.dumps(expected_json, ensure_ascii=False) if not isinstance(expected_json, str) else expected_json,
        tags=tags,
    )
    db.session.add(c)
    db.session.commit()
    return c


def list_cases(scene: Optional[str] = None) -> List[Dict[str, Any]]:
    q = EvaluationCase.query
    if scene:
        q = q.filter_by(scene=scene)
    return [c.to_dict() for c in q.order_by(EvaluationCase.id.desc()).all()]


def list_runs(scene: Optional[str] = None) -> List[Dict[str, Any]]:
    q = EvaluationRun.query
    if scene:
        q = q.filter_by(scene=scene)
    return [r.to_dict() for r in q.order_by(EvaluationRun.id.desc()).all()]


def list_results(run_id: int) -> List[Dict[str, Any]]:
    rows = EvaluationResult.query.filter_by(run_id=run_id).all()
    return [r.to_dict() for r in rows]


# ---------- 评估执行 ----------

def run_evaluation(
    scene: str,
    name: str,
    prompt_code: Optional[str] = None,
    prompt_version: Optional[str] = None,
) -> EvaluationRun:
    """
    对指定场景执行一次评估
    支持 scene: profile_extract / job_extract
    可选切换 prompt_code/version 来做控制变量实验
    """
    cases = EvaluationCase.query.filter_by(scene=scene).all()
    if not cases:
        raise ValueError(f"场景 {scene} 暂无测试样本")

    # 临时禁用其他版本的 Prompt（仅在切换版本时启用指定的那条）
    swapped_back = []
    if prompt_code and prompt_version:
        target = PromptTemplate.query.filter_by(
            code=prompt_code, version=prompt_version
        ).first()
        if not target:
            raise ValueError(f"未找到 Prompt 模板 {prompt_code}@{prompt_version}")
        # 把同 code 的其他版本临时置 0
        others = (PromptTemplate.query
                  .filter(PromptTemplate.code == prompt_code,
                          PromptTemplate.id != target.id,
                          PromptTemplate.is_active == 1).all())
        for o in others:
            o.is_active = 0
            swapped_back.append(o.id)
        target.is_active = 1
        db.session.commit()

    run = EvaluationRun(
        scene=scene, name=name,
        prompt_code=prompt_code, prompt_version=prompt_version,
        total_cases=len(cases), passed_cases=0,
        accuracy=0, avg_latency=0,
        status="running",
    )
    db.session.add(run)
    db.session.commit()

    svc = get_llm_service()
    run.model = svc.model
    db.session.commit()

    passed = 0
    latencies: List[int] = []
    detail_metrics: Dict[str, Any] = {}

    for c in cases:
        start = time.time()
        try:
            inp = safe_extract_json(c.input_json, default={}) or {}
            if scene == "profile_extract":
                output = svc.extract_user_profile(inp.get("raw_text", ""))
            elif scene == "job_extract":
                output = svc.extract_job_features(
                    title=inp.get("title", ""),
                    company=inp.get("company", ""),
                    description=inp.get("description", ""),
                )
            else:
                # 通用：把 input 当 user 内容直接发
                output = svc.chat_json(
                    scene=scene,
                    user_prompt=json.dumps(inp, ensure_ascii=False),
                )

            expected = safe_extract_json(c.expected_json, default={}) or {}
            score, diff = _eval_json(expected, output)
            ok = score >= 80.0
            if ok:
                passed += 1
            elapsed = int((time.time() - start) * 1000)
            latencies.append(elapsed)

            db.session.add(EvaluationResult(
                run_id=run.id, case_id=c.id,
                output_json=json.dumps(output, ensure_ascii=False),
                passed=1 if ok else 0,
                score=score,
                latency_ms=elapsed,
                diff=diff,
            ))
        except Exception as e:
            elapsed = int((time.time() - start) * 1000)
            latencies.append(elapsed)
            db.session.add(EvaluationResult(
                run_id=run.id, case_id=c.id,
                output_json=None,
                passed=0, score=0, latency_ms=elapsed,
                diff=f"异常: {e}",
            ))

    run.passed_cases = passed
    run.accuracy = round(passed / len(cases) * 100, 2)
    run.avg_latency = int(sum(latencies) / len(latencies)) if latencies else 0
    run.status = "finished"
    detail_metrics["latency_p50"] = sorted(latencies)[len(latencies) // 2] if latencies else 0
    detail_metrics["latency_max"] = max(latencies) if latencies else 0
    run.extra_metrics = json.dumps(detail_metrics, ensure_ascii=False)
    db.session.commit()
    return run


def _eval_json(expected: Any, actual: Any) -> (float, str):
    """
    简单 JSON 字段一致性评分：
      - 顶层 dict：按 key 命中率打分（key 缺失或值类型不一致计 0；嵌套递归）
      - 顶层 list：长度一致 + 元素逐一匹配（仅匹配字典 key 命中率）
    返回 (score 0-100, diff 字符串)
    """
    diffs: List[str] = []
    score = _diff_score(expected, actual, "", diffs)
    return round(score, 2), "; ".join(diffs[:30])


def _diff_score(exp: Any, act: Any, path: str, diffs: List[str]) -> float:
    if isinstance(exp, dict):
        if not isinstance(act, dict):
            diffs.append(f"{path}: 期望 dict 实际 {type(act).__name__}")
            return 0.0
        if not exp:
            return 100.0
        sub = []
        for k, v in exp.items():
            sub.append(_diff_score(v, act.get(k), f"{path}.{k}", diffs))
        return sum(sub) / len(sub)
    if isinstance(exp, list):
        if not isinstance(act, list):
            diffs.append(f"{path}: 期望 list 实际 {type(act).__name__}")
            return 0.0
        if not exp:
            return 100.0 if not act else 50.0
        # 长度匹配 50% + 内容匹配 50%
        len_score = 100.0 if len(act) == len(exp) else max(0.0, (1 - abs(len(exp) - len(act)) / max(len(exp), 1)) * 100)
        n = min(len(exp), len(act))
        if n == 0:
            return len_score * 0.5
        sub = [_diff_score(exp[i], act[i], f"{path}[{i}]", diffs) for i in range(n)]
        content_score = sum(sub) / n
        return len_score * 0.5 + content_score * 0.5
    # 标量
    if exp is None:
        return 100.0
    if act is None:
        diffs.append(f"{path}: 期望 {exp!r} 实际 null")
        return 0.0
    if str(exp).strip() == str(act).strip():
        return 100.0
    if str(exp).strip().lower() in str(act).strip().lower() or str(act).strip().lower() in str(exp).strip().lower():
        return 60.0
    diffs.append(f"{path}: 期望 {exp!r} 实际 {act!r}")
    return 0.0


# ---------- 内置示例样本 ----------

def seed_sample_cases() -> int:
    """植入若干样例测试集（便于快速演示评估流程）"""
    samples = [
        ("profile_extract", "样本-Python 求职者", {
            "raw_text": "我叫张同学，2024 届本科毕业生，计算机专业，希望在北京从事 Python 后端开发，期望薪资 15k 左右。在校期间用 Flask 写过博客系统，掌握 MySQL、Redis。"
        }, {
            "target_position": "Python 后端开发", "target_city": "北京",
            "expected_salary": "15k", "job_type": "全职",
            "skills": [{"name": "Python"}, {"name": "Flask"}, {"name": "MySQL"}],
        }, "本科,Python,后端"),
        ("profile_extract", "样本-数据分析实习生", {
            "raw_text": "本人统计学硕士在读，希望寻找上海地区的数据分析实习岗位，每周到岗 4 天。熟练使用 SQL、Python（pandas、numpy）和 Tableau。"
        }, {
            "target_position": "数据分析", "target_city": "上海", "job_type": "实习",
            "skills": [{"name": "SQL"}, {"name": "Python"}, {"name": "Tableau"}],
        }, "硕士,数据分析,实习"),
        ("job_extract", "样本-后端岗位", {
            "title": "Python 后端开发工程师", "company": "示例科技",
            "description": "职责：使用 Python/Flask 开发 API；优化 MySQL/Redis 性能。要求：熟悉 Python、Flask、MySQL、Redis；本科及以上学历。"
        }, {
            "skills": ["Python", "Flask", "MySQL", "Redis"],
            "degree_required": "本科",
        }, "后端"),
    ]
    inserted = 0
    for scene, name, inp, exp, tags in samples:
        if EvaluationCase.query.filter_by(scene=scene, name=name).first():
            continue
        add_case(scene, name, inp, exp, tags)
        inserted += 1
    return inserted
