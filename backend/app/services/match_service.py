# -*- coding: utf-8 -*-
"""
岗位匹配服务
两阶段：规则评分 → LLM 重排
"""
import json
import uuid
import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import desc

from ..extensions import db
from ..models import Job, MatchResult, UserProfile
from ..utils.text import normalize_degree, parse_salary, safe_truncate
from .profile_service import get_profile
from .llm_service import get_llm_service

logger = logging.getLogger(__name__)


# ---------- 规则评分 ----------

DEFAULT_WEIGHTS = {
    "skill": 0.35,
    "experience": 0.25,
    "degree": 0.15,
    "intent": 0.15,
    "keyword": 0.10,
}


def _score_skill(user_skills: List[str], job_skills: List[str]) -> float:
    """技能匹配率（0-100）"""
    if not job_skills:
        return 60.0  # 岗位未明确技能，给中性分
    if not user_skills:
        return 0.0
    user_set = {s.lower() for s in user_skills if s}
    hits = 0
    for j in job_skills:
        if not j:
            continue
        if j.lower() in user_set:
            hits += 1
            continue
        # 包含匹配（处理子串如 "Python" vs "Python3"）
        for u in user_set:
            if j.lower() in u or u in j.lower():
                hits += 1
                break
    return min(100.0, hits / len(job_skills) * 100.0)


def _score_experience(works_count: int, projects_count: int, exp_required: str) -> float:
    """经验匹配（0-100）"""
    base = min(100.0, (works_count * 25 + projects_count * 15))
    if not exp_required:
        return max(60.0, base)
    if "不限" in exp_required or "应届" in exp_required or "在校" in exp_required:
        return 100.0 if works_count == 0 else min(100.0, base + 10)
    # 简单按数字推断
    digits = [int(x) for x in __import__("re").findall(r"\d+", exp_required)]
    if not digits:
        return base
    need = max(digits)
    user_years = works_count  # 粗略：按工作条数估算
    if user_years >= need:
        return 100.0
    if need == 0:
        return 100.0
    return max(20.0, user_years / need * 100.0)


def _score_degree(user_degree: Optional[str], job_degree: Optional[str]) -> float:
    """学历匹配（0-100）"""
    if not job_degree or "不限" in job_degree:
        return 100.0
    u = normalize_degree(user_degree or "")
    j = normalize_degree(job_degree or "")
    if u == 0:
        return 60.0
    if j == 0:
        return 100.0
    if u >= j:
        return 100.0
    return max(20.0, u / j * 100.0)


def _score_intent(profile: Dict[str, Any], job: Dict[str, Any]) -> float:
    """求职意向匹配（城市/行业/薪资）"""
    score = 0.0
    cnt = 0
    # 城市
    p_city = (profile.get("target_city") or "").strip()
    j_city = (job.get("city") or "").strip()
    if p_city or j_city:
        cnt += 1
        if not p_city or not j_city:
            score += 70.0
        elif p_city in j_city or j_city in p_city:
            score += 100.0
        else:
            score += 30.0
    # 行业
    p_ind = (profile.get("target_industry") or "").strip()
    j_ind = (job.get("industry") or "").strip()
    if p_ind or j_ind:
        cnt += 1
        if not p_ind or not j_ind:
            score += 70.0
        elif p_ind in j_ind or j_ind in p_ind:
            score += 100.0
        else:
            score += 50.0
    # 薪资
    p_min, p_max = parse_salary(profile.get("expected_salary") or "")
    j_min = job.get("salary_min")
    j_max = job.get("salary_max")
    if p_min and j_max:
        cnt += 1
        if j_max >= p_min:
            score += 100.0
        else:
            ratio = j_max / p_min
            score += max(20.0, ratio * 100.0)
    if cnt == 0:
        return 60.0
    return score / cnt


def _score_keyword(user_text: str, job_keywords: List[str]) -> float:
    """关键词覆盖度"""
    if not job_keywords:
        return 60.0
    if not user_text:
        return 0.0
    text = user_text.lower()
    hits = sum(1 for k in job_keywords if k and k.lower() in text)
    return min(100.0, hits / len(job_keywords) * 100.0)


def _build_user_keywords_text(profile: Dict[str, Any]) -> str:
    """聚合用户文本，用于关键词覆盖度计算"""
    parts = [profile.get("summary") or "", profile.get("raw_text") or ""]
    for w in profile.get("work_experiences") or []:
        parts.append(w.get("description") or "")
        parts.append(w.get("achievements") or "")
    for p in profile.get("project_experiences") or []:
        parts.append(p.get("description") or "")
        parts.append(p.get("achievements") or "")
        parts.append(p.get("tech_stack") or "")
    for s in profile.get("skills") or []:
        parts.append(s.get("name") if isinstance(s, dict) else str(s))
    return " ".join([p for p in parts if p])


def rule_score_job(profile: Dict[str, Any], job: Dict[str, Any]) -> Dict[str, float]:
    """规则评分；返回各维度分与综合分"""
    user_skills = [
        (s.get("name") if isinstance(s, dict) else str(s))
        for s in (profile.get("skills") or [])
        if (s.get("name") if isinstance(s, dict) else str(s))
    ]
    job_skills = [s.strip() for s in (job.get("skills") or "").split(",") if s.strip()]
    job_keywords = [k.strip() for k in (job.get("keywords") or "").split(",") if k.strip()]

    works_cnt = len(profile.get("work_experiences") or [])
    projects_cnt = len(profile.get("project_experiences") or [])

    # 用户最高学历
    user_degree = ""
    for e in profile.get("educations") or []:
        if normalize_degree(e.get("degree") or "") > normalize_degree(user_degree):
            user_degree = e.get("degree") or ""

    skill_s = _score_skill(user_skills, job_skills)
    exp_s = _score_experience(works_cnt, projects_cnt, job.get("experience") or "")
    deg_s = _score_degree(user_degree, job.get("degree"))
    intent_s = _score_intent(profile, job)
    kw_s = _score_keyword(_build_user_keywords_text(profile), job_keywords)

    final = (
        skill_s * DEFAULT_WEIGHTS["skill"]
        + exp_s * DEFAULT_WEIGHTS["experience"]
        + deg_s * DEFAULT_WEIGHTS["degree"]
        + intent_s * DEFAULT_WEIGHTS["intent"]
        + kw_s * DEFAULT_WEIGHTS["keyword"]
    )
    return {
        "skill_score": round(skill_s, 2),
        "experience_score": round(exp_s, 2),
        "degree_score": round(deg_s, 2),
        "intent_score": round(intent_s, 2),
        "keyword_score": round(kw_s, 2),
        "rule_score": round(final, 2),
    }


# ---------- 主流程 ----------

def run_match(
    user_id: int,
    top_k: int = 10,
    use_llm_rerank: bool = True,
    keyword: str = "",
    city: str = "",
) -> Dict[str, Any]:
    """
    执行一次岗位匹配
    步骤：
      1. 取出全部活跃岗位（可按 keyword/city 预筛）
      2. 规则评分 → 取 top_k
      3. LLM 重排（可关闭，便于做对比实验）
      4. 写入 match_results 表
    返回 {match_round, results: [...]}
    """
    profile = get_profile(user_id)
    if not profile:
        raise ValueError("用户画像不存在，请先创建/解析画像")

    q = Job.query.filter(Job.status == "active")
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            (Job.title.like(like)) | (Job.skills.like(like)) | (Job.keywords.like(like))
        )
    if city:
        q = q.filter(Job.city.like(f"%{city}%"))
    jobs = q.order_by(desc(Job.id)).limit(500).all()  # 上限 500 条参与初筛

    scored: List[Dict[str, Any]] = []
    for j in jobs:
        d = j.to_dict(with_detail=False)
        scores = rule_score_job(profile, d)
        scored.append({"job": d, "scores": scores})

    scored.sort(key=lambda x: x["scores"]["rule_score"], reverse=True)
    top = scored[:top_k]

    match_round = uuid.uuid4().hex[:12]

    # LLM 重排
    llm_map: Dict[int, Dict[str, Any]] = {}
    if use_llm_rerank and top:
        try:
            jobs_for_llm = []
            for it in top:
                jd = it["job"]
                jobs_for_llm.append({
                    "id": jd["id"],
                    "title": jd["title"],
                    "company": jd.get("company"),
                    "city": jd.get("city"),
                    "salary": jd.get("salary"),
                    "experience": jd.get("experience"),
                    "degree": jd.get("degree"),
                    "industry": jd.get("industry"),
                    "skills": jd.get("skills"),
                    "keywords": jd.get("keywords"),
                })
            profile_lite = {
                "summary": profile.get("summary"),
                "target_position": profile.get("target_position"),
                "target_industry": profile.get("target_industry"),
                "target_city": profile.get("target_city"),
                "expected_salary": profile.get("expected_salary"),
                "job_type": profile.get("job_type"),
                "skills": profile.get("skills"),
                "work_experiences": [
                    {k: w.get(k) for k in ("company", "position", "description", "achievements")}
                    for w in (profile.get("work_experiences") or [])
                ],
                "project_experiences": [
                    {k: p.get(k) for k in ("name", "role", "tech_stack", "description", "achievements")}
                    for p in (profile.get("project_experiences") or [])
                ],
                "educations": profile.get("educations"),
            }
            profile_json = safe_truncate(
                json.dumps(profile_lite, ensure_ascii=False), 6000
            )
            jobs_json = safe_truncate(
                json.dumps(jobs_for_llm, ensure_ascii=False), 6000
            )
            llm_results = get_llm_service().rerank_jobs(profile_json, jobs_json)
            for r in llm_results or []:
                jid = r.get("job_id") or r.get("id")
                if jid is None:
                    continue
                try:
                    llm_map[int(jid)] = r
                except Exception:
                    continue
        except Exception as e:
            logger.exception("LLM 重排失败，仅用规则评分: %s", e)

    # 写入 match_results & 计算最终分
    final_results: List[Dict[str, Any]] = []
    # 清理本用户旧的当前轮次（保留历史轮次便于对比实验）
    db.session.commit()

    for rank_idx, it in enumerate(top, start=1):
        jd = it["job"]
        s = it["scores"]
        llm = llm_map.get(jd["id"])
        llm_score = float(llm["score"]) if llm and llm.get("score") is not None else None
        # 最终分 = 规则 0.5 + LLM 0.5（LLM 缺失时退化为规则）
        if llm_score is not None:
            final_score = round(s["rule_score"] * 0.5 + llm_score * 0.5, 2)
        else:
            final_score = s["rule_score"]

        mr = MatchResult(
            user_id=user_id,
            job_id=jd["id"],
            match_round=match_round,
            rule_score=s["rule_score"],
            llm_score=llm_score,
            final_score=final_score,
            skill_score=s["skill_score"],
            experience_score=s["experience_score"],
            degree_score=s["degree_score"],
            intent_score=s["intent_score"],
            keyword_score=s["keyword_score"],
            reason=(llm or {}).get("reason"),
            gaps=(llm or {}).get("gaps"),
            tips=(llm or {}).get("tips"),
            rank=rank_idx,
        )
        db.session.add(mr)
        final_results.append({
            "job": jd,
            "scores": s,
            "llm_score": llm_score,
            "final_score": final_score,
            "reason": (llm or {}).get("reason"),
            "gaps": (llm or {}).get("gaps"),
            "tips": (llm or {}).get("tips"),
            "rank": rank_idx,
        })

    db.session.commit()

    # 按 final_score 重新排序返回（LLM 排序可能改变名次）
    final_results.sort(key=lambda x: x["final_score"] or 0, reverse=True)
    for i, r in enumerate(final_results, start=1):
        r["rank"] = i

    return {
        "match_round": match_round,
        "use_llm_rerank": use_llm_rerank,
        "results": final_results,
    }


def list_match_history(user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    """查询历史匹配批次（按 round 聚合）"""
    rows = (MatchResult.query
            .filter_by(user_id=user_id)
            .order_by(MatchResult.created_at.desc())
            .limit(limit).all())
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        grouped.setdefault(r.match_round or "", []).append(r.to_dict())
    return [
        {"match_round": k, "items": v, "count": len(v)}
        for k, v in grouped.items()
    ]
