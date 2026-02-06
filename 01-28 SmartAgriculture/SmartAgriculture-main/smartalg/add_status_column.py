#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加传感器状态列脚本
功能：为现有的t_sensor表添加status列
"""

import sqlite3
import os

# 数据库文件路径
DB_PATH = os.path.join(os.path.dirname(__file__), 'dbfile', 'sa.db')

def add_status_column():
    """
    为t_sensor表添加status列
    """
    try:
        # 连接到SQLite数据库
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print(f"连接到数据库: {DB_PATH}")
        
        # 检查t_sensor表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='t_sensor';")
        if not cursor.fetchone():
            print("t_sensor表不存在，跳过操作")
            conn.close()
            return
        
        # 检查status列是否已存在
        cursor.execute("PRAGMA table_info(t_sensor);")
        columns = [column[1] for column in cursor.fetchall()]
        if 'status' in columns:
            print("status列已存在，跳过操作")
            conn.close()
            return
        
        # 为t_sensor表添加status列，默认值为1
        cursor.execute("ALTER TABLE t_sensor ADD COLUMN status INTEGER DEFAULT 1;")
        conn.commit()
        print("成功为t_sensor表添加status列，默认值为1")
        
        # 关闭连接
        conn.close()
        print("操作完成！")
    except Exception as e:
        print(f"操作失败: {str(e)}")

if __name__ == "__main__":
    add_status_column()
