# -*- coding: utf-8 -*-
"""
Blueprint 注册中心
"""
from flask import Flask


def register_routes(app: Flask) -> None:
    from .profile import bp as profile_bp
    from .job import bp as job_bp
    from .match import bp as match_bp
    from .resume import bp as resume_bp
    from .prompt import bp as prompt_bp
    from .evaluation import bp as evaluation_bp
    from .system import bp as system_bp

    app.register_blueprint(profile_bp, url_prefix="/api/profile")
    app.register_blueprint(job_bp, url_prefix="/api/jobs")
    app.register_blueprint(match_bp, url_prefix="/api/match")
    app.register_blueprint(resume_bp, url_prefix="/api/resume")
    app.register_blueprint(prompt_bp, url_prefix="/api/prompts")
    app.register_blueprint(evaluation_bp, url_prefix="/api/evaluation")
    app.register_blueprint(system_bp, url_prefix="/api/system")
