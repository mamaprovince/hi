# -*- coding: utf-8 -*-
"""
应用配置
所有敏感配置必须从环境变量读取，禁止硬编码
"""
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# 加载 backend/.env
_basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
load_dotenv(os.path.join(_basedir, ".env"))


class Config:
    """基础配置类"""

    # Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-please-change")
    JSON_AS_ASCII = False  # 中文不转义

    # 数据库
    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "123456")
    DB_NAME = os.environ.get("DB_NAME", "jobs")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{quote_plus(DB_PASSWORD)}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 3600,
        "pool_pre_ping": True,
    }

    # 大模型（OpenAI 兼容协议）
    LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "deepseek")
    LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com/v1")
    LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
    LLM_MODEL = os.environ.get("LLM_MODEL", "deepseek-chat")
    LLM_TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", 0.3))
    LLM_TIMEOUT = int(os.environ.get("LLM_TIMEOUT", 60))
    LLM_MAX_RETRIES = int(os.environ.get("LLM_MAX_RETRIES", 2))

    # 导出目录（绝对路径）
    EXPORT_DIR = os.environ.get(
        "EXPORT_DIR",
        os.path.join(_basedir, "storage", "exports"),
    )
    if not os.path.isabs(EXPORT_DIR):
        EXPORT_DIR = os.path.join(_basedir, EXPORT_DIR)

    # 跨域
    CORS_ORIGINS = [
        o.strip() for o in os.environ.get(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",") if o.strip()
    ]
