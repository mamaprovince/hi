# -*- coding: utf-8 -*-
"""
统一响应封装
所有 API 返回 {code, msg, data} 三段式结构
"""
from flask import jsonify
from typing import Any, Optional


def ok(data: Any = None, msg: str = "ok"):
    """成功响应"""
    return jsonify({"code": 0, "msg": msg, "data": data})


def fail(msg: str = "error", code: int = 400, data: Any = None,
         http_status: Optional[int] = None):
    """失败响应；http_status 不传则默认 200，业务通过 code 区分"""
    resp = jsonify({"code": code, "msg": msg, "data": data})
    if http_status:
        resp.status_code = http_status
    return resp
