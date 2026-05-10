# -*- coding: utf-8 -*-
"""
岗位采集服务
说明：
  - 国内主流招聘平台（Boss/猎聘/拉勾/智联）均存在反爬与登录限制，直接抓取
    JSON 接口需要风控验证。本服务设计为可插拔的采集器：
      1) sample 内置高质量样例数据，覆盖多专业 / 多城市 / 多薪资段，便于
         论文实验、控制变量评估与系统演示。
      2) http_url 通过 requests + BeautifulSoup 解析公开 HTML 页面，作为
         可扩展接入点，必要时由用户提供合规 URL 列表。
  - 所有采集结果统一通过 job_service.upsert_job() 入库。
"""
import logging
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

from .job_service import upsert_job

logger = logging.getLogger(__name__)


# 内置样例岗位数据（覆盖论文场景所需的多样性）
SAMPLE_JOBS: List[Dict[str, Any]] = [
    {
        "source": "sample", "external_id": "S001",
        "title": "Python 后端开发工程师", "company": "星河科技",
        "city": "北京", "salary": "15-25K", "experience": "1-3年", "degree": "本科",
        "industry": "互联网", "job_type": "全职",
        "description": "负责公司核心业务系统的后端开发与维护，参与高并发服务架构设计。",
        "responsibilities": "1. 使用 Python/Flask 开发后端 API；\n2. 优化 MySQL/Redis 性能；\n3. 编写单元测试与文档。",
        "requirements": "1. 本科及以上学历，计算机相关专业；\n2. 熟悉 Python、Flask、SQLAlchemy；\n3. 熟悉 MySQL、Redis、Linux；\n4. 有大模型/NLP 项目经验优先。",
        "url": "https://example.com/job/S001",
        "posted_at": "2025-09-01",
    },
    {
        "source": "sample", "external_id": "S002",
        "title": "数据分析师", "company": "明远数据",
        "city": "上海", "salary": "12-20K", "experience": "1-3年", "degree": "本科",
        "industry": "数据服务", "job_type": "全职",
        "description": "面向业务部门提供数据分析报告与决策支持。",
        "responsibilities": "1. 使用 SQL、Python 进行数据清洗与分析；\n2. 搭建业务指标体系；\n3. 输出可视化报告（Tableau/PowerBI）。",
        "requirements": "1. 熟练 SQL、Python（pandas、numpy）；\n2. 熟悉数据可视化工具；\n3. 良好的逻辑思维与表达能力；\n4. 有用户行为分析经验优先。",
        "url": "https://example.com/job/S002",
        "posted_at": "2025-09-03",
    },
    {
        "source": "sample", "external_id": "S003",
        "title": "前端开发工程师（Vue3）", "company": "云栖网络",
        "city": "杭州", "salary": "15-22K", "experience": "1-3年", "degree": "本科",
        "industry": "互联网", "job_type": "全职",
        "description": "参与 SaaS 产品的前端架构与组件开发。",
        "responsibilities": "1. 使用 Vue3、Vite、TypeScript 开发业务组件；\n2. 与设计师/后端协作，落地交互；\n3. 优化前端性能与工程化。",
        "requirements": "1. 熟悉 Vue3、Vite、Pinia、TypeScript；\n2. 熟悉 Element Plus / Naive UI；\n3. 良好的工程化与组件抽象能力。",
        "url": "https://example.com/job/S003",
        "posted_at": "2025-09-05",
    },
    {
        "source": "sample", "external_id": "S004",
        "title": "算法工程师（NLP）", "company": "智合 AI",
        "city": "北京", "salary": "25-40K", "experience": "3-5年", "degree": "硕士",
        "industry": "人工智能", "job_type": "全职",
        "description": "负责大模型在 B 端业务场景的应用与调优。",
        "responsibilities": "1. 大语言模型微调与 Prompt 工程；\n2. 检索增强生成（RAG）系统建设；\n3. 与产品/工程协作落地业务。",
        "requirements": "1. 硕士及以上，CS/AI 相关；\n2. 熟悉 PyTorch、Transformers；\n3. 有 LLM/RAG 项目经验；\n4. 熟悉 Python 工程实践。",
        "url": "https://example.com/job/S004",
        "posted_at": "2025-09-04",
    },
    {
        "source": "sample", "external_id": "S005",
        "title": "Java 后端开发工程师", "company": "鼎元金融",
        "city": "深圳", "salary": "18-28K", "experience": "3-5年", "degree": "本科",
        "industry": "金融科技", "job_type": "全职",
        "description": "金融交易系统后端研发。",
        "responsibilities": "1. 使用 SpringBoot 开发交易微服务；\n2. 性能调优与压测；\n3. 数据库与缓存方案设计。",
        "requirements": "1. 熟悉 Java、SpringBoot、MyBatis；\n2. 熟悉 MySQL、Redis、Kafka；\n3. 有金融/支付行业经验优先。",
        "url": "https://example.com/job/S005",
        "posted_at": "2025-09-02",
    },
    {
        "source": "sample", "external_id": "S006",
        "title": "AI 产品经理", "company": "灵犀科技",
        "city": "上海", "salary": "20-35K", "experience": "3-5年", "degree": "本科",
        "industry": "人工智能", "job_type": "全职",
        "description": "负责 AI 应用产品规划与落地。",
        "responsibilities": "1. AI 产品需求调研与方案设计；\n2. 与算法、研发、设计协同；\n3. 数据驱动的产品迭代。",
        "requirements": "1. 3 年以上互联网/AI 产品经验；\n2. 熟悉 LLM/智能助手类产品；\n3. 优秀的逻辑与协作能力。",
        "url": "https://example.com/job/S006",
        "posted_at": "2025-09-06",
    },
    {
        "source": "sample", "external_id": "S007",
        "title": "数据科学实习生", "company": "蓝鲸数据",
        "city": "北京", "salary": "200-300/天", "experience": "在校生", "degree": "本科",
        "industry": "数据服务", "job_type": "实习",
        "description": "面向研究生/高年级本科生的实习岗位。",
        "responsibilities": "1. 参与数据建模与特征工程；\n2. 训练并评估机器学习模型；\n3. 撰写技术报告。",
        "requirements": "1. 计算机、统计、数学相关专业；\n2. 熟悉 Python、scikit-learn；\n3. 至少一周到岗 4 天，连续 3 个月。",
        "url": "https://example.com/job/S007",
        "posted_at": "2025-09-08",
    },
    {
        "source": "sample", "external_id": "S008",
        "title": "全栈开发工程师", "company": "极客星空",
        "city": "广州", "salary": "16-26K", "experience": "1-3年", "degree": "本科",
        "industry": "互联网", "job_type": "全职",
        "description": "参与 SaaS 产品从 0 到 1 的研发。",
        "responsibilities": "1. Vue3 + Flask 全栈开发；\n2. 数据库设计与 API 接口；\n3. CI/CD 与部署。",
        "requirements": "1. 熟悉 Vue3、Flask 或 FastAPI；\n2. 熟悉 MySQL；\n3. 有 Docker 经验优先。",
        "url": "https://example.com/job/S008",
        "posted_at": "2025-09-10",
    },
    {
        "source": "sample", "external_id": "S009",
        "title": "运营专员（用户增长）", "company": "新潮传媒",
        "city": "成都", "salary": "8-12K", "experience": "1-3年", "degree": "本科",
        "industry": "互联网营销", "job_type": "全职",
        "description": "负责 C 端用户增长与活动运营。",
        "responsibilities": "1. 制定增长策略并执行；\n2. 拉新/促活/留存数据分析；\n3. 与产品、设计协作落地。",
        "requirements": "1. 1 年以上互联网运营经验；\n2. 熟悉 Excel、SQL；\n3. 有数据驱动思维。",
        "url": "https://example.com/job/S009",
        "posted_at": "2025-09-07",
    },
    {
        "source": "sample", "external_id": "S010",
        "title": "测试开发工程师", "company": "信达科技",
        "city": "南京", "salary": "12-18K", "experience": "1-3年", "degree": "本科",
        "industry": "互联网", "job_type": "全职",
        "description": "构建自动化测试体系。",
        "responsibilities": "1. 接口/UI 自动化测试用例；\n2. 性能测试与压测；\n3. 测试平台建设。",
        "requirements": "1. 熟悉 Python、pytest；\n2. 熟悉 Selenium/Playwright；\n3. 有 CI 集成经验。",
        "url": "https://example.com/job/S010",
        "posted_at": "2025-09-09",
    },
]


def crawl_sample_jobs() -> Dict[str, Any]:
    """加载内置样例数据并入库"""
    inserted, updated = 0, 0
    from ..models import Job
    for j in SAMPLE_JOBS:
        existed = Job.query.filter_by(
            source=j["source"], external_id=j["external_id"]
        ).first()
        upsert_job(j)
        if existed:
            updated += 1
        else:
            inserted += 1
    return {
        "source": "sample",
        "inserted": inserted,
        "updated": updated,
        "total": len(SAMPLE_JOBS),
    }


def crawl_from_urls(urls: List[str], source: str = "http") -> Dict[str, Any]:
    """
    通用 HTML 抓取（演示版）：从用户提供的公开岗位详情页抽取标题/公司/正文。
    生产场景请替换为目标平台的真实解析规则。
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }
    inserted = 0
    failed: List[Dict[str, str]] = []

    for url in urls:
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            html = resp.text
            soup = BeautifulSoup(html, "lxml")
            title = (soup.find("title").text if soup.find("title") else "").strip()
            # 粗略抽取：取所有可见文本作为描述
            text = soup.get_text("\n", strip=True)
            payload = {
                "source": source,
                "external_id": url,
                "title": title or "未识别岗位",
                "company": "",
                "url": url,
                "description": text[:5000],
            }
            upsert_job(payload)
            inserted += 1
        except Exception as e:
            logger.warning("抓取失败 %s: %s", url, e)
            failed.append({"url": url, "error": str(e)})

    return {"source": source, "inserted": inserted, "failed": failed}
