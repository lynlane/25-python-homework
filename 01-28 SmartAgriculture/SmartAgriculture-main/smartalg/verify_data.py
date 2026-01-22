#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证生成的传感器数据
"""

from flask_models import db, app, SensorData
from datetime import datetime, timedelta

def verify_generated_data():
    """
    验证生成的传感器数据
    """
    print("开始验证生成的传感器数据...")
    
    with app.app_context():
        # 获取当前时间和3个月前的时间
        now = datetime.now()
        three_months_ago = now - timedelta(days=90)
        
        # 查询最近3个月的数据总数
        total_count = SensorData.query.filter(
            SensorData.dt >= three_months_ago,
            SensorData.dt <= now
        ).count()
        
        print(f"最近3个月的数据总数: {total_count}")
        
        # 查询最早的10条数据
        earliest_data = SensorData.query.filter(
            SensorData.dt >= three_months_ago,
            SensorData.dt <= now
        ).order_by(SensorData.dt.asc()).limit(10).all()
        
        print("\n最早的10条数据:")
        for data in earliest_data:
            print(f"时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, CO2: {data.carbon_dioxide}")
        
        # 查询最近的10条数据
        latest_data = SensorData.query.filter(
            SensorData.dt >= three_months_ago,
            SensorData.dt <= now
        ).order_by(SensorData.dt.desc()).limit(10).all()
        
        print("\n最近的10条数据:")
        for data in latest_data:
            print(f"时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, CO2: {data.carbon_dioxide}")
        
        # 检查数据是否带有随机噪声项
        print("\n检查数据随机性...")
        
        # 查询连续10条数据的温度变化
        consecutive_data = SensorData.query.filter(
            SensorData.dt >= three_months_ago,
            SensorData.dt <= now
        ).order_by(SensorData.dt.asc()).limit(100).all()
        
        temperatures = [data.air_temperature for data in consecutive_data]
        
        # 计算温度的标准差
        if len(temperatures) > 1:
            import statistics
            std_dev = statistics.stdev(temperatures)
            print(f"温度标准差: {std_dev:.2f}")
            if std_dev > 0.5:  # 标准差大于0.5表示有随机波动
                print("✓ 数据带有随机噪声项")
            else:
                print("✗ 数据随机噪声不明显")
        
        print("\n数据验证完成!")

if __name__ == "__main__":
    verify_generated_data()
