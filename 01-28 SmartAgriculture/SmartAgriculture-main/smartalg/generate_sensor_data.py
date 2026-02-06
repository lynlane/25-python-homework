#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成最近3个月的传感器数据并写入数据库
"""

import datetime
import time
from sqlalchemy.exc import IntegrityError

# 导入项目模块
from flask_models import db, app, SensorData
from sensor_reader import random_generate_data

def generate_last_3_months_data(greenhouse_id=1, interval_minutes=10):
    """
    生成最近3个月的传感器数据并写入数据库
    
    Args:
        greenhouse_id: 温室ID，默认为1
        interval_minutes: 数据间隔，默认为10分钟
    """
    print("开始生成最近3个月的传感器数据...")
    
    # 计算时间范围
    end_time = datetime.datetime.now()
    start_time = end_time - datetime.timedelta(days=90)  # 最近3个月
    
    # 计算总数据点数
    total_minutes = int((end_time - start_time).total_seconds() / 60)
    total_points = total_minutes // interval_minutes
    
    print(f"时间范围: {start_time} 到 {end_time}")
    print(f"数据间隔: {interval_minutes}分钟")
    print(f"总数据点数: {total_points}")
    
    # 生成数据并写入数据库
    current_time = start_time
    success_count = 0
    duplicate_count = 0
    error_count = 0
    
    for i in range(total_points):
        try:
            # 生成传感器数据，带有随机噪声项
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
            
            # 写入数据库
            db.session.add(sd)
            db.session.commit()
            
            success_count += 1
            
            # 每生成1000条数据打印一次进度
            if success_count % 1000 == 0:
                print(f"已生成 {success_count}/{total_points} 条数据")
                
        except IntegrityError:
            # 处理重复数据
            db.session.rollback()
            duplicate_count += 1
        except Exception as e:
            # 处理其他错误
            db.session.rollback()
            error_count += 1
            print(f"生成数据时出错: {e}")
        finally:
            # 更新当前时间
            current_time += datetime.timedelta(minutes=interval_minutes)
    
    # 打印统计信息
    print(f"\n数据生成完成!")
    print(f"成功生成: {success_count} 条数据")
    print(f"重复数据: {duplicate_count} 条")
    print(f"错误数据: {error_count} 条")
    print(f"总数据点: {total_points} 条")

if __name__ == "__main__":
    # 创建Flask应用上下文
    with app.app_context():
        # 生成数据
        generate_last_3_months_data()
