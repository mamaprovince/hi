# -*- coding: utf-8 -*-
"""
Flask 应用工厂
"""
import os
import logging
from flask import Flask, jsonify
from .config import Config
from .extensions import db, cors


def create_app(config_class: type = Config) -> Flask:
    """应用工厂方法"""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 确保导出目录存在
    os.makedirs(app.config["EXPORT_DIR"], exist_ok=True)

    # 日志
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )

    # 初始化扩展
    db.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    # 注册 Blueprint
    from .routes import register_routes
    register_routes(app)

    # 注册全局错误处理
    register_error_handlers(app)

    # 健康检查
    @app.get("/api/health")
    def health():
        return jsonify({"code": 0, "msg": "ok", "data": {"status": "running"}})

    return app


def register_error_handlers(app: Flask) -> None:
    """全局异常返回 JSON"""

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"code": 404, "msg": "资源不存在", "data": None}), 404

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"code": 400, "msg": str(e), "data": None}), 400

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception(e)
        return jsonify({"code": 500, "msg": "服务器内部错误", "data": None}), 500

    @app.errorhandler(Exception)
    def unhandled(e):
        app.logger.exception(e)
        return jsonify({"code": 500, "msg": f"未处理异常: {e}", "data": None}), 500
