# -*- coding: utf-8 -*-
"""
LLM 输出 JSON 解析工具
大模型返回的 JSON 经常带 ```json 包装、前后说明等噪声，需要兼容解析
"""
import json
import re
from typing import Any


def extract_json(text: str) -> Any:
    """
    从大模型返回文本中提取 JSON 对象/数组。
    依次尝试:
      1. 直接 json.loads
      2. 剥离 ```json ... ``` 代码块
      3. 截取从第一个 { 或 [ 到最后一个 } 或 ] 之间的内容
    全部失败抛出 ValueError
    """
    if text is None:
        raise ValueError("LLM 返回为空")

    if not isinstance(text, str):
        text = str(text)

    raw = text.strip()

    # 1. 直接解析
    try:
        return json.loads(raw)
    except Exception:
        pass

    # 2. 代码块包裹
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw, flags=re.IGNORECASE)
    if fence:
        candidate = fence.group(1).strip()
        try:
            return json.loads(candidate)
        except Exception:
            pass

    # 3. 暴力截取首尾括号
    for opener, closer in (("{", "}"), ("[", "]")):
        first = raw.find(opener)
        last = raw.rfind(closer)
        if first != -1 and last != -1 and last > first:
            candidate = raw[first:last + 1]
            try:
                return json.loads(candidate)
            except Exception:
                continue

    raise ValueError(f"无法从 LLM 输出中解析 JSON: {raw[:200]}")


def safe_extract_json(text: str, default: Any = None) -> Any:
    """异常时返回 default，不抛异常"""
    try:
        return extract_json(text)
    except Exception:
        return default
