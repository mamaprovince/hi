# -*- coding: utf-8 -*-
"""
文本处理工具：分词、关键词提取、薪资解析、技能归一化
"""
import re
from typing import List, Tuple, Optional

import jieba
import jieba.analyse

# 常见技术/职业关键词词典，作为 jieba 自定义词
_TECH_DICT = [
    "Python", "Java", "C++", "C#", "Go", "Golang", "Rust", "Kotlin", "Swift",
    "JavaScript", "TypeScript", "Vue", "Vue3", "React", "Angular", "Node.js",
    "Flask", "Django", "FastAPI", "Spring", "SpringBoot", "Spring Boot",
    "MySQL", "PostgreSQL", "Redis", "MongoDB", "Elasticsearch", "Kafka",
    "Docker", "Kubernetes", "K8s", "Linux", "Nginx", "Git", "Jenkins",
    "Hadoop", "Spark", "Flink", "Hive", "Tableau", "PowerBI",
    "PyTorch", "TensorFlow", "LLM", "DeepSeek", "ChatGPT", "Prompt",
    "数据分析", "数据挖掘", "机器学习", "深度学习", "自然语言处理", "计算机视觉",
    "前端开发", "后端开发", "全栈", "测试工程师", "产品经理", "运营",
]

for _w in _TECH_DICT:
    jieba.add_word(_w)

# 停用词（精简版，足够求职场景）
_STOPWORDS = set([
    "的", "了", "和", "与", "及", "或", "等", "是", "在", "有", "对", "我们",
    "公司", "团队", "工作", "岗位", "职位", "任职", "要求", "职责", "负责",
    "能够", "具有", "熟悉", "熟练", "掌握", "了解", "经验", "以上", "优先",
    "相关", "良好", "较强", "能力", "可", "可以", "必须", "需要", "进行",
    "完成", "参与", "推动", "提升", "保证", "确保",
])


def cut_words(text: str) -> List[str]:
    """中文分词"""
    if not text:
        return []
    words = jieba.lcut(text)
    return [w.strip() for w in words if w.strip()]


def extract_keywords(text: str, top_k: int = 20) -> List[str]:
    """基于 TF-IDF 提取关键词"""
    if not text:
        return []
    keywords = jieba.analyse.extract_tags(text, topK=top_k)
    return [k for k in keywords if k not in _STOPWORDS and len(k) > 1]


def extract_skills(text: str) -> List[str]:
    """从文本中提取已知技能词；命中 _TECH_DICT 词典"""
    if not text:
        return []
    found = []
    lower = text
    for w in _TECH_DICT:
        if w in lower or w.lower() in lower.lower():
            if w not in found:
                found.append(w)
    return found


def parse_salary(salary: str) -> Tuple[Optional[int], Optional[int]]:
    """
    解析薪资字符串，返回 (min_k, max_k)，单位千
    支持: "10-15K", "10k-15k", "1.5万-3万", "15K·13薪", "面议"
    """
    if not salary:
        return None, None
    s = salary.replace(" ", "")

    # 万 → 转换为 k（1万 = 10k）
    wan_match = re.findall(r"(\d+(?:\.\d+)?)\s*万", s)
    if wan_match:
        nums = [float(x) * 10 for x in wan_match]
        if len(nums) == 1:
            return int(nums[0]), int(nums[0])
        return int(min(nums)), int(max(nums))

    # k 或 K
    k_match = re.findall(r"(\d+(?:\.\d+)?)\s*[kK]", s)
    if k_match:
        nums = [float(x) for x in k_match]
        if len(nums) == 1:
            return int(nums[0]), int(nums[0])
        return int(min(nums)), int(max(nums))

    # 纯数字范围（如 "8000-12000"）
    digit_range = re.findall(r"(\d{3,6})", s)
    if digit_range:
        nums = [int(x) / 1000 for x in digit_range]
        if len(nums) == 1:
            return int(nums[0]), int(nums[0])
        return int(min(nums)), int(max(nums))

    return None, None


def normalize_degree(degree: str) -> int:
    """学历转数字便于比较：高中=1, 大专=2, 本科=3, 硕士=4, 博士=5"""
    if not degree:
        return 0
    d = degree.strip()
    mapping = {
        "高中": 1, "中专": 1,
        "大专": 2, "专科": 2, "高职": 2,
        "本科": 3, "学士": 3,
        "硕士": 4, "研究生": 4, "MBA": 4,
        "博士": 5, "博士后": 5,
    }
    for k, v in mapping.items():
        if k in d:
            return v
    if "不限" in d:
        return 0
    return 0


def safe_truncate(text: str, n: int = 4000) -> str:
    """限制传给大模型的文本长度，避免超长"""
    if not text:
        return ""
    if len(text) <= n:
        return text
    return text[: n - 3] + "..."
