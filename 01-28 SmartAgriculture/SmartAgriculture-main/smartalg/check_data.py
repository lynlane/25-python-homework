#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库中生成的数据是否存在问题
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from smutils import app
from flask_models import SensorData, db

def main():
    """
    主函数，检查数据库中的数据
    """
    with app.app_context():
        print("开始检查数据库中的数据...")
        
        # 获取最新的10条数据
        latest_data = db.session.query(SensorData).order_by(SensorData.dt.desc()).limit(10).all()
        print(f"最新的10条数据:\n{'='*50}")
        
        # 打印数据
        for data in latest_data:
            print(f"时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, 光照: {data.light_intensity}")
        
        # 检查是否所有数据都相同
        if len(latest_data) > 0:
            first_data = latest_data[0]
            all_same = True
            for data in latest_data[1:]:
                if (data.air_temperature != first_data.air_temperature or
                    data.air_moisture != first_data.air_moisture or
                    data.light_intensity != first_data.light_intensity):
                    all_same = False
                    break
            
            if all_same:
                print("\n⚠️  警告：最新的10条数据完全相同！")
            else:
                print("\n✅  最新的10条数据存在差异，生成正常。")
        
        # 检查不同时间段的数据
        print(f"\n{'='*50}\n检查不同时间段的数据:\n{'='*50}")
        
        # 获取不同时间段的数据
        time_points = [
            db.session.query(SensorData).order_by(SensorData.dt.asc()).first(),
            db.session.query(SensorData).filter(SensorData.dt.like('%2026-01-07%')).first(),
            db.session.query(SensorData).filter(SensorData.dt.like('%2026-01-08%')).first()
        ]
        
        for i, data in enumerate(time_points):
            if data:
                print(f"时间点 {i+1} - 时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, 光照: {data.light_intensity}")
        
        # 统计不同温度值的数量
        print(f"\n{'='*50}\n统计不同温度值的数量:\n{'='*50}")
        
        # 获取所有温度值
        temps = db.session.query(SensorData.air_temperature).all()
        temp_set = set()
        for temp in temps:
            temp_set.add(temp[0])
        
        print(f"总共有 {len(temp_set)} 个不同的温度值")
        print(f"温度值范围: {min(temp_set)} - {max(temp_set)}")
        
        if len(temp_set) < 5:
            print("\n⚠️  警告：温度值种类过少，数据可能存在问题！")
        else:
            print("\n✅  温度值种类正常，数据生成正常。")

if __name__ == "__main__":
    main()
