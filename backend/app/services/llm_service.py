# -*- coding: utf-8 -*-
"""
大模型服务（OpenAI 兼容协议）
统一抽象，支持任何遵循 OpenAI Chat Completions 协议的服务：
  - DeepSeek (https://api.deepseek.com/v1)
  - OpenAI   (https://api.openai.com/v1)
  - 通义千问 (https://dashscope.aliyuncs.com/compatible-mode/v1)
  - Moonshot (https://api.moonshot.cn/v1)
  - 智谱 GLM (https://open.bigmodel.cn/api/paas/v4)
所有 Key 与 BaseURL 来自环境变量，禁止硬编码
"""
import json
import time
import logging
from typing import Any, Dict, List, Optional

from flask import current_app

from ..extensions import db
from ..models import LLMLog, PromptTemplate
from ..prompts import get_default_prompt
from ..utils.json_parse import extract_json

logger = logging.getLogger(__name__)


class LLMService:
    """大模型客户端封装"""

    def __init__(self):
        cfg = current_app.config
        self.provider = cfg.get("LLM_PROVIDER", "deepseek")
        self.base_url = cfg.get("LLM_BASE_URL", "")
        self.api_key = cfg.get("LLM_API_KEY", "")
        self.model = cfg.get("LLM_MODEL", "deepseek-chat")
        self.temperature = float(cfg.get("LLM_TEMPERATURE", 0.3))
        self.timeout = int(cfg.get("LLM_TIMEOUT", 60))
        self.max_retries = int(cfg.get("LLM_MAX_RETRIES", 2))

        # 延迟构造 OpenAI client
        self._client = None

    @property
    def client(self):
        """OpenAI 兼容 client（按需初始化）"""
        if self._client is None:
            from openai import OpenAI
            import httpx
            if not self.api_key:
                raise RuntimeError("LLM_API_KEY 未配置，请在 backend/.env 中填入")
            # 显式构造 httpx.Client，避开 openai 1.5x 内部
            # 把 proxies 关键字传给新版 httpx(>=0.28) 引发的兼容性错误
            http_client = httpx.Client(
                timeout=httpx.Timeout(self.timeout),
                follow_redirects=True,
            )
            self._client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url or None,
                timeout=self.timeout,
                max_retries=self.max_retries,
                http_client=http_client,
            )
        return self._client

    # ---------- Prompt 模板加载 ----------

    def _load_prompt(self, code: str) -> Dict[str, str]:
        """优先从数据库读取启用版本的 Prompt，没有则用默认"""
        try:
            tpl: Optional[PromptTemplate] = (
                PromptTemplate.query
                .filter_by(code=code, is_active=1)
                .order_by(PromptTemplate.id.desc())
                .first()
            )
            if tpl and (tpl.system_prompt or tpl.user_prompt):
                return {
                    "system": tpl.system_prompt or "",
                    "user": tpl.user_prompt or "",
                }
        except Exception as e:
            logger.warning("读取 Prompt 模板失败，使用默认：%s", e)
        return get_default_prompt(code)

    # ---------- 核心方法 ----------

    def chat(
        self,
        scene: str,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        json_mode: bool = True,
        temperature: Optional[float] = None,
    ) -> str:
        """
        通用聊天接口
        - scene: 场景编码，用于日志区分（profile_extract / job_extract / ...）
        - json_mode: True 时尝试启用 OpenAI 风格 JSON 模式（兼容服务可能忽略）
        返回 LLM 原始字符串响应
        """
        messages: List[Dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        params: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
        }
        if json_mode:
            # 兼容服务大多支持 response_format={"type":"json_object"}
            params["response_format"] = {"type": "json_object"}

        start = time.time()
        log = LLMLog(
            scene=scene,
            model=self.model,
            provider=self.provider,
            prompt=_compose_log_prompt(system_prompt, user_prompt),
        )

        try:
            try:
                resp = self.client.chat.completions.create(**params)
            except Exception as first_err:
                # response_format 不被支持时回退
                if json_mode and "response_format" in str(first_err):
                    params.pop("response_format", None)
                    resp = self.client.chat.completions.create(**params)
                else:
                    raise

            content = resp.choices[0].message.content or ""
            usage = getattr(resp, "usage", None)
            log.response = content
            if usage:
                log.tokens_input = getattr(usage, "prompt_tokens", None)
                log.tokens_output = getattr(usage, "completion_tokens", None)
            log.status = "success"
            return content

        except Exception as e:
            log.status = "error"
            log.error_msg = str(e)
            logger.exception("LLM 调用失败 scene=%s: %s", scene, e)
            raise
        finally:
            log.latency_ms = int((time.time() - start) * 1000)
            try:
                db.session.add(log)
                db.session.commit()
            except Exception as e2:
                db.session.rollback()
                logger.warning("LLM 日志写入失败: %s", e2)

    def chat_json(
        self,
        scene: str,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> Any:
        """聊天 + 自动解析 JSON"""
        text = self.chat(
            scene=scene,
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            json_mode=True,
            temperature=temperature,
        )
        return extract_json(text)

    # ---------- 业务封装 ----------

    def extract_user_profile(self, raw_text: str) -> Dict[str, Any]:
        """从用户自述抽取结构化画像"""
        tpl = self._load_prompt("profile_extract")
        user_prompt = tpl["user"].format(raw_text=raw_text or "")
        return self.chat_json("profile_extract", user_prompt, tpl["system"])

    def extract_job_features(self, title: str, company: str, description: str) -> Dict[str, Any]:
        """抽取岗位特征"""
        tpl = self._load_prompt("job_extract")
        user_prompt = tpl["user"].format(
            title=title or "", company=company or "", description=description or ""
        )
        return self.chat_json("job_extract", user_prompt, tpl["system"])

    def rerank_jobs(self, profile_json: str, jobs_json: str) -> List[Dict[str, Any]]:
        """对 Top-N 岗位 LLM 语义重排"""
        tpl = self._load_prompt("match_rerank")
        user_prompt = tpl["user"].format(
            profile_json=profile_json, jobs_json=jobs_json
        )
        result = self.chat_json("match_rerank", user_prompt, tpl["system"])
        # 兼容大模型返回 {"results":[...]} 或直接数组
        if isinstance(result, dict):
            for k in ("results", "data", "items", "list"):
                if k in result and isinstance(result[k], list):
                    return result[k]
            return [result]
        return result if isinstance(result, list) else []

    def generate_resume(self, profile_json: str, job_json: str) -> Dict[str, Any]:
        """生成定制化简历内容"""
        tpl = self._load_prompt("resume_generate")
        user_prompt = tpl["user"].format(
            profile_json=profile_json, job_json=job_json
        )
        return self.chat_json("resume_generate", user_prompt, tpl["system"])


def _compose_log_prompt(sys_p: Optional[str], user_p: str) -> str:
    """合成日志保存用的完整 prompt"""
    lines = []
    if sys_p:
        lines.append("[SYSTEM]\n" + sys_p)
    lines.append("[USER]\n" + (user_p or ""))
    return "\n\n".join(lines)


def get_llm_service() -> LLMService:
    """获取 LLM Service 实例（每次创建轻量对象，便于测试）"""
    return LLMService()
