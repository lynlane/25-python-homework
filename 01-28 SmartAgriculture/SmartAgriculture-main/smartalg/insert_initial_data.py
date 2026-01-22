#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
插入初始数据，包括大棚信息等
"""

from flask_models import db, app, Greenhouse

def insert_initial_data():
    """
    插入初始数据
    """
    print("开始插入初始数据...")
    
    with app.app_context():
        # 检查是否已有大棚数据
        greenhouse_count = Greenhouse.query.count()
        
        if greenhouse_count == 0:
            # 插入默认大棚数据
            greenhouse = Greenhouse(name="默认大棚")
            db.session.add(greenhouse)
            db.session.commit()
            print("插入默认大棚数据成功!")
        else:
            print("大棚数据已存在，跳过插入!")

if __name__ == "__main__":
    insert_initial_data()
