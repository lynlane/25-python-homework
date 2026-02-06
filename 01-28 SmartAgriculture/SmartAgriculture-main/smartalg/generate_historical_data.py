#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成历史传感器数据，使用修改后的模拟数据生成器
"""

import sys
import os
from datetime import datetime, timedelta

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask_models import db, SensorData
from sensor_reader import random_generate_data
from smutils import app


def generate_historical_data(greenhouse_id=1, days=7, interval_minutes=5):
    """
    生成历史传感器数据并保存到数据库
    
    Args:
        greenhouse_id: 温室ID
        days: 生成多少天的数据
        interval_minutes: 数据间隔（分钟）
    """
    with app.app_context():
        print(f"开始生成温室 {greenhouse_id} 的历史数据...")
        print(f"生成时间范围: {days}天")
        print(f"数据间隔: {interval_minutes}分钟")
        
        # 计算总数据点数
        total_points = (days * 24 * 60) // interval_minutes
        print(f"总数据点数: {total_points}")
        
        # 清空现有数据
        print("清空现有数据...")
        db.session.query(SensorData).filter(SensorData.greenhouse_id == greenhouse_id).delete()
        db.session.commit()
        
        # 生成数据 - 确保时间戳是整10分钟
        # 将当前时间调整到最近的整10分钟
        now = datetime.now()
        adjusted_now = now - timedelta(minutes=now.minute % 10, seconds=now.second, microseconds=now.microsecond)
        current_time = adjusted_now - timedelta(days=days)
        
        for i in range(total_points):
            # 生成传感器数据 - 传递当前时间点，确保数据与时间对应
            sensor_data = random_generate_data(dt=current_time)
            
            # 创建数据库记录
            sd = SensorData(
                greenhouse_id=greenhouse_id,
                carbon_dioxide=sensor_data['carbon_dioxide'],
                air_temperature=sensor_data['air_temperature'],
                air_moisture=sensor_data['air_moisture'],
                light_intensity=sensor_data['light_intensity'],
                soil_temperature=sensor_data['soil_temperature'],
                soil_moisture=sensor_data['soil_moisture'],
                dt=current_time
            )
            
            # 添加到数据库
            db.session.add(sd)
            
            # 每100条数据提交一次
            if (i + 1) % 100 == 0:
                db.session.commit()
                print(f"已生成 {i + 1}/{total_points} 条数据...")
            
            # 更新时间 - 确保每次增加整10分钟
            current_time += timedelta(minutes=interval_minutes)
        
        # 最后提交剩余数据
        db.session.commit()
        print(f"历史数据生成完成！共生成 {total_points} 条数据。")


if __name__ == "__main__":
    # 生成7天的历史数据，每5分钟一条
    generate_historical_data(greenhouse_id=1, days=7, interval_minutes=5)