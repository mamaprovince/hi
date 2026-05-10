# -*- coding: utf-8 -*-
"""
岗位服务
"""
import json
from typing import Any, Dict, List, Optional

from sqlalchemy import or_

from ..extensions import db
from ..models import Job
from ..utils.text import extract_keywords, extract_skills, parse_salary


def upsert_job(payload: Dict[str, Any]) -> Job:
    """
    岗位入库（按 source + external_id 去重；缺失时退化为 title+company 去重）
    """
    job: Optional[Job] = None
    if payload.get("source") and payload.get("external_id"):
        job = Job.query.filter_by(
            source=payload["source"],
            external_id=str(payload["external_id"]),
        ).first()
    if not job and payload.get("title") and payload.get("company"):
        job = Job.query.filter_by(
            title=payload["title"], company=payload["company"]
        ).first()
    if not job:
        job = Job()
        db.session.add(job)

    # 字段写入
    for f in ("source", "title", "company", "city", "salary", "experience",
              "degree", "industry", "job_type", "description",
              "responsibilities", "requirements", "url", "posted_at"):
        if f in payload and payload[f] is not None:
            setattr(job, f, payload[f])
    if "external_id" in payload and payload["external_id"] is not None:
        job.external_id = str(payload["external_id"])

    # 自动解析薪资
    smin, smax = parse_salary(job.salary or "")
    if smin is not None:
        job.salary_min = smin
    if smax is not None:
        job.salary_max = smax

    # 自动提取关键词与技能（基于规则）
    full_text = " ".join([
        job.title or "", job.description or "",
        job.responsibilities or "", job.requirements or "",
    ])
    if not job.keywords:
        job.keywords = ",".join(extract_keywords(full_text, 15))
    if not job.skills:
        job.skills = ",".join(extract_skills(full_text))

    db.session.commit()
    return job


def list_jobs(
    keyword: str = "",
    city: str = "",
    industry: str = "",
    page: int = 1,
    page_size: int = 20,
) -> Dict[str, Any]:
    """分页查询"""
    q = Job.query.filter(Job.status == "active")
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(or_(
            Job.title.like(like),
            Job.company.like(like),
            Job.keywords.like(like),
            Job.skills.like(like),
        ))
    if city:
        q = q.filter(Job.city.like(f"%{city}%"))
    if industry:
        q = q.filter(Job.industry.like(f"%{industry}%"))

    total = q.count()
    items = (q.order_by(Job.id.desc())
             .offset((page - 1) * page_size)
             .limit(page_size).all())
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [j.to_dict() for j in items],
    }


def get_job_detail(job_id: int) -> Optional[Dict[str, Any]]:
    """详情"""
    job = Job.query.get(job_id)
    if not job:
        return None
    return job.to_dict(with_detail=True)


def parse_job_with_llm(job_id: int) -> Dict[str, Any]:
    """调用 LLM 抽取岗位特征并写回"""
    from .llm_service import get_llm_service
    job = Job.query.get(job_id)
    if not job:
        raise ValueError("岗位不存在")
    desc = "\n".join([
        job.description or "",
        ("职责:\n" + job.responsibilities) if job.responsibilities else "",
        ("要求:\n" + job.requirements) if job.requirements else "",
    ])
    parsed = get_llm_service().extract_job_features(
        title=job.title, company=job.company or "", description=desc,
    )
    if isinstance(parsed, dict):
        if parsed.get("skills"):
            job.skills = ",".join([str(x) for x in parsed["skills"]])
        if parsed.get("keywords"):
            job.keywords = ",".join([str(x) for x in parsed["keywords"]])
        job.parsed_json = json.dumps(parsed, ensure_ascii=False)
    db.session.commit()
    return parsed
