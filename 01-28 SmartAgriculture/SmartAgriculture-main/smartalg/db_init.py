#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
用于创建数据库表和添加测试数据
"""

import os
# 先添加调试信息，打印当前工作目录和数据库路径
print(f"当前工作目录: {os.getcwd()}")

# 导入flask_models，这样会执行其中的路径定义
from flask_models import app, db, Greenhouse, Sensor, SQLITEDB_PATH
print(f"SQLite数据库路径: {SQLITEDB_PATH}")
print(f"数据库文件是否存在: {os.path.exists(SQLITEDB_PATH)}")
print(f"数据库目录是否存在: {os.path.exists(os.path.dirname(SQLITEDB_PATH))}")


def init_database():
    """
    初始化数据库
    - 创建所有表
    - 添加测试数据
    """
    with app.app_context():
        try:
            # 创建所有表
            print("开始创建数据库表...")
            db.create_all()
            print("数据库表创建成功！")
            
            # 添加测试数据
            print("开始添加测试数据...")
            
            # 检查是否已有测试温室
            greenhouse_count = Greenhouse.query.count()
            if greenhouse_count == 0:
                # 创建测试温室
                test_greenhouse = Greenhouse(name="测试温室")
                db.session.add(test_greenhouse)
                db.session.commit()
                print(f"创建测试温室成功，ID: {test_greenhouse.id}")
                
                # 创建测试传感器
                test_sensors = [
                    Sensor(name="二氧化碳传感器", sensor_type="carbon_dioxide", position="温室中央", 
                           greenhouse_id=test_greenhouse.id, alert_threshold=2500.0),
                    Sensor(name="温度传感器", sensor_type="temperature", position="温室顶部", 
                           greenhouse_id=test_greenhouse.id, alert_threshold=35.0),
                    Sensor(name="湿度传感器", sensor_type="humidity", position="温室底部", 
                           greenhouse_id=test_greenhouse.id, alert_threshold=80.0)
                ]
                
                for sensor in test_sensors:
                    db.session.add(sensor)
                db.session.commit()
                print(f"创建{len(test_sensors)}个测试传感器成功")
            else:
                print("已存在温室数据，跳过测试数据创建")
            
            print("数据库初始化完成！")
            return True
            
        except Exception as e:
            print(f"数据库初始化失败: {str(e)}")
            db.session.rollback()
            return False
        finally:
            db.session.close()


def drop_database():
    """
    删除所有数据库表
    警告：此操作会删除所有数据，请谨慎使用！
    """
    with app.app_context():
        try:
            print("开始删除数据库表...")
            db.drop_all()
            print("数据库表删除成功！")
            return True
        except Exception as e:
            print(f"数据库表删除失败: {str(e)}")
            return False
        finally:
            db.session.close()


if __name__ == "__main__":
    # 运行数据库初始化
    init_database()
