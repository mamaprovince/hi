# -*- coding: utf-8 -*-
"""
Prompt 默认模板集合
所有大模型输出严格使用 JSON 格式约束
"""

# 用户画像抽取
PROFILE_EXTRACT_SYSTEM = (
    "你是一名专业的求职信息分析助手，擅长从中文非结构化文本中抽取结构化求职信息。"
    "请始终输出严格符合 JSON 的内容，不要包含任何解释、注释或代码块标记。"
    "字段缺失时填 null 或空数组，不得编造未提供的信息。"
)

PROFILE_EXTRACT_USER = """请从下面的用户自述中抽取结构化求职画像，并严格输出 JSON。

用户自述：
{raw_text}

输出 JSON Schema:
{{
  "target_position": "目标岗位 / null",
  "target_industry": "目标行业 / null",
  "target_city": "目标城市 / null",
  "expected_salary": "期望薪资字符串 / null",
  "job_type": "全职 / 实习 / 兼职 / null",
  "summary": "自我评价 / null",
  "educations": [
    {{"school":"","degree":"","major":"","start_date":"","end_date":"","description":""}}
  ],
  "work_experiences": [
    {{"company":"","position":"","start_date":"","end_date":"","description":"","achievements":""}}
  ],
  "project_experiences": [
    {{"name":"","role":"","start_date":"","end_date":"","tech_stack":"","description":"","achievements":""}}
  ],
  "skills": [
    {{"name":"","level":"熟练/掌握/了解","category":"编程/工具/语言/其他"}}
  ]
}}

要求：
1. 严格按照上述 Schema 输出，不要新增或减少字段。
2. 时间格式优先 YYYY.MM 或 YYYY-MM。
3. 不得编造用户未提及的内容。"""

# 岗位特征抽取
JOB_EXTRACT_SYSTEM = (
    "你是岗位信息分析助手，擅长从中文岗位描述中抽取结构化要求。"
    "请始终输出严格符合 JSON 的内容，不要包含任何解释或代码块标记。"
)

JOB_EXTRACT_USER = """请从下面的岗位信息中抽取结构化要求并输出 JSON。

岗位标题: {title}
公司: {company}
岗位描述/职责/要求:
{description}

输出 JSON Schema:
{{
  "skills": ["技能词1","技能词2"],
  "keywords": ["关键词1","关键词2"],
  "experience_required": "经验要求字符串 / null",
  "degree_required": "学历要求 / null",
  "responsibilities_summary": "岗位职责简述 / null",
  "key_points": ["核心要点1","核心要点2"]
}}

要求：
1. 技能与关键词去重并归一化（如 Python、Java、SQL）。
2. 严格 JSON。"""

# 岗位匹配重排
MATCH_RERANK_SYSTEM = (
    "你是求职岗位匹配专家。请基于用户画像与候选岗位列表，给出匹配度评分、推荐理由、能力差距与建议。"
    "请始终输出严格符合 JSON 的内容，不要包含任何解释。"
)

MATCH_RERANK_USER = """以下是用户画像与候选岗位列表，请对每个候选岗位输出匹配评估。

【用户画像】
{profile_json}

【候选岗位（已经过规则初筛）】
{jobs_json}

请输出 JSON 数组，数组每一项对应一个候选岗位，字段如下：
[
  {{
    "job_id": <候选岗位的 id，整数>,
    "score": <0-100 的整数或浮点数>,
    "reason": "推荐理由（突出匹配点，2-3 句）",
    "gaps": "用户在该岗位上的能力差距（具体、可执行）",
    "tips": "针对该岗位的简历或面试建议"
  }}
]

要求：
1. 严格输出 JSON 数组，不要额外文字。
2. 评分需结合：技能匹配、经验匹配、学历匹配、求职意向（城市/行业/薪资）匹配。
3. 不能编造用户未提供的信息。"""

# 简历定制生成
RESUME_GENERATE_SYSTEM = (
    "你是专业中文简历撰写顾问，擅长根据目标岗位生成针对性强、突出匹配点的简历。"
    "请始终输出严格符合 JSON 的内容，不要包含任何解释或代码块标记。"
    "禁止编造用户未提供的工作经历或项目经历，但可以优化语言表达、突出与目标岗位相关的成果。"
)

RESUME_GENERATE_USER = """请基于目标岗位与用户画像，生成一份针对性强的中文简历。

【目标岗位】
{job_json}

【用户画像（含原始经历）】
{profile_json}

请输出 JSON，字段如下：
{{
  "name": "姓名（如未提供则使用 '求职者'）",
  "contact": {{"phone":"","email":"","city":""}},
  "summary": "针对目标岗位的求职意向与定位（2-3 句）",
  "highlights": ["核心亮点1","核心亮点2","核心亮点3"],
  "educations": [
    {{"school":"","degree":"","major":"","start_date":"","end_date":"","description":""}}
  ],
  "work_experiences": [
    {{"company":"","position":"","start_date":"","end_date":"","description":"","achievements":["量化成果1","量化成果2"]}}
  ],
  "project_experiences": [
    {{"name":"","role":"","start_date":"","end_date":"","tech_stack":"","description":"","achievements":["量化成果1","量化成果2"]}}
  ],
  "skills": [
    {{"name":"","level":""}}
  ],
  "self_evaluation": "自我评价（结合目标岗位需求，2-4 句）"
}}

要求：
1. 严格 JSON。
2. 经历内容来自用户画像，可润色但不得虚构。
3. 突出与目标岗位匹配的成果与技能；achievements 优先使用量化数据。"""


PROMPTS = {
    "profile_extract": {
        "system": PROFILE_EXTRACT_SYSTEM,
        "user": PROFILE_EXTRACT_USER,
    },
    "job_extract": {
        "system": JOB_EXTRACT_SYSTEM,
        "user": JOB_EXTRACT_USER,
    },
    "match_rerank": {
        "system": MATCH_RERANK_SYSTEM,
        "user": MATCH_RERANK_USER,
    },
    "resume_generate": {
        "system": RESUME_GENERATE_SYSTEM,
        "user": RESUME_GENERATE_USER,
    },
}


def get_default_prompt(code: str) -> dict:
    """获取默认 Prompt（system + user 模板）"""
    return PROMPTS.get(code, {"system": "", "user": ""})
