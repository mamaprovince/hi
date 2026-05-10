# -*- coding: utf-8 -*-
"""
扩展集中管理
"""
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

# 数据库实例
db = SQLAlchemy()

# 跨域实例
cors = CORS()
