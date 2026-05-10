# -*- coding: utf-8 -*-
"""
后端入口
启动方式:
    python run.py
"""
import os
from app import create_app

# 创建 Flask 应用实例
app = create_app()

if __name__ == "__main__":
    # 监听端口可通过环境变量调整
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
