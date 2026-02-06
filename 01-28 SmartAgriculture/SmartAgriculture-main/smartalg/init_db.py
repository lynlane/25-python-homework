#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户系统 - 数据库初始化
文档路径：doc/user_system.md
所属部分：后端实现
功能：初始化数据库，创建用户表并添加默认管理员账号
"""

from flask_models import db, app, User
from werkzeug.security import generate_password_hash

def init_database():
    """
    初始化数据库，创建所有表结构
    """
    print("开始初始化数据库...")
    
    with app.app_context():
        # 先删除现有的t_user表（如果存在），确保表结构是最新的
        User.__table__.drop(db.engine, checkfirst=True)
        print("旧的t_user表已删除!")
        
        # 创建所有表结构
        db.create_all()
        print("数据库表结构创建完成!")
        
        # 添加默认管理员用户
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            hashed_password = generate_password_hash('admin')
            admin = User(
                username='admin',
                password=hashed_password,
                permission_level=2,  # 管理员权限
                status=1  # 已通过审核
            )
            db.session.add(admin)
            db.session.commit()
            print("默认管理员账号创建完成: admin/admin")

if __name__ == "__main__":
    init_database()
