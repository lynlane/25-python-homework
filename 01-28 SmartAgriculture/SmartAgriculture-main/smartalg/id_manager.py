#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ID管理工具
功能：查找表中的最小空位ID
"""

from sqlalchemy import func


def find_min_available_id(db, model):
    """
    查找指定模型表中的最小空位ID
    
    Args:
        db: SQLAlchemy数据库实例
        model: SQLAlchemy模型类
    
    Returns:
        int: 最小的可用ID
    """
    try:
        # 获取表中所有已使用的ID
        used_ids = db.session.query(model.id).all()
        used_ids = [id[0] for id in used_ids]
        
        if not used_ids:
            # 如果表为空，返回1
            return 1
        
        # 排序已使用的ID
        used_ids.sort()
        
        # 查找最小空位
        min_id = 1
        for id in used_ids:
            if id > min_id:
                break
            min_id = id + 1
        
        return min_id
    except Exception as e:
        print(f"查找最小空位ID时出错: {str(e)}")
        # 出错时返回当前最大ID+1
        max_id = db.session.query(func.max(model.id)).scalar()
        return (max_id or 0) + 1


def is_id_available(db, model, id_value):
    """
    检查指定ID是否可用
    
    Args:
        db: SQLAlchemy数据库实例
        model: SQLAlchemy模型类
        id_value: 要检查的ID值
    
    Returns:
        bool: ID是否可用
    """
    try:
        existing = db.session.query(model).filter(model.id == id_value).first()
        return existing is None
    except Exception as e:
        print(f"检查ID是否可用时出错: {str(e)}")
        return False
