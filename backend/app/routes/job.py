# -*- coding: utf-8 -*-
"""
岗位与采集路由
"""
from flask import Blueprint, request

from ..services.job_service import list_jobs, get_job_detail, parse_job_with_llm, upsert_job
from ..services.crawler_service import crawl_sample_jobs, crawl_from_urls
from ..utils.response import ok, fail

bp = Blueprint("job", __name__)


@bp.get("")
def list_all_jobs():
    """岗位列表"""
    keyword = request.args.get("keyword", "").strip()
    city = request.args.get("city", "").strip()
    industry = request.args.get("industry", "").strip()
    page = int(request.args.get("page", 1) or 1)
    page_size = int(request.args.get("page_size", 20) or 20)
    return ok(list_jobs(keyword, city, industry, page, page_size))


@bp.get("/<int:job_id>")
def job_detail(job_id: int):
    """岗位详情"""
    data = get_job_detail(job_id)
    if not data:
        return fail("岗位不存在", code=404)
    return ok(data)


@bp.post("")
def create_job():
    """手动新增岗位（便于调试和补充样本）"""
    payload = request.get_json(silent=True) or {}
    if not payload.get("title"):
        return fail("title 不能为空", code=400)
    j = upsert_job(payload)
    return ok(j.to_dict(with_detail=True))


@bp.post("/<int:job_id>/parse")
def parse_job(job_id: int):
    """LLM 抽取岗位结构化特征"""
    try:
        parsed = parse_job_with_llm(job_id)
        return ok(parsed)
    except ValueError as e:
        return fail(str(e), code=404)
    except Exception as e:
        return fail(f"LLM 解析失败: {e}", code=500)


@bp.post("/crawl")
def trigger_crawl():
    """
    触发岗位采集
    body: {
      "type": "sample" | "urls",
      "urls": ["https://..."]   # 当 type=urls 时使用
    }
    """
    payload = request.get_json(silent=True) or {}
    crawl_type = (payload.get("type") or "sample").lower()
    if crawl_type == "sample":
        return ok(crawl_sample_jobs())
    if crawl_type == "urls":
        urls = payload.get("urls") or []
        if not urls:
            return fail("urls 不能为空", code=400)
        return ok(crawl_from_urls(urls))
    return fail("未知的 type，仅支持 sample / urls", code=400)
