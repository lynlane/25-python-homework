#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试数据存储功能
用于验证传感器数据能够正确保存到数据库
"""

from flask_models import app, db, SensorData, Greenhouse
from smutils import random_generate_data


def test_data_storage():
    """
    测试数据存储功能
    - 生成模拟传感器数据
    - 保存到数据库
    - 查询并验证数据
    """
    with app.app_context():
        try:
            print("开始测试数据存储功能...")
            
            # 检查是否有温室数据
            greenhouse = Greenhouse.query.first()
            if not greenhouse:
                print("没有找到温室数据，创建测试温室...")
                greenhouse = Greenhouse(name="测试温室")
                db.session.add(greenhouse)
                db.session.commit()
                print(f"创建测试温室成功，ID: {greenhouse.id}")
            
            print(f"使用温室: {greenhouse.name} (ID: {greenhouse.id})")
            
            # 生成模拟数据
            print("生成模拟传感器数据...")
            sensor_data = random_generate_data()
            print(f"生成的数据: {sensor_data}")
            
            # 保存到数据库
            print("保存数据到数据库...")
            sd = SensorData(
                greenhouse_id=greenhouse.id,
                carbon_dioxide=sensor_data['carbon_dioxide'],
                air_temperature=sensor_data['air_temperature'],
                air_moisture=sensor_data['air_moisture'],
                light_intensity=sensor_data['light_intensity'],
                soil_temperature=sensor_data['soil_temperature'],
                soil_moisture=sensor_data['soil_moisture']
            )
            db.session.add(sd)
            db.session.commit()
            print(f"数据保存成功，ID: {sd.id}")
            
            # 查询验证
            print("查询验证数据...")
            saved_data = SensorData.query.filter_by(id=sd.id).first()
            if saved_data:
                print(f"查询到的数据: {saved_data.to_dict()}")
                print("数据存储验证成功！")
                
                # 查询最近的10条数据
                recent_data = SensorData.query.order_by(SensorData.dt.desc()).limit(10).all()
                print(f"\n最近10条传感器数据:")
                for data in recent_data:
                    print(f"{data.dt}: 温度={data.air_temperature}°C, 湿度={data.air_moisture}%")
                
                return True
            else:
                print("数据存储验证失败！")
                return False
                
        except Exception as e:
            print(f"测试数据存储失败: {str(e)}")
            db.session.rollback()
            return False
        finally:
            db.session.close()


if __name__ == "__main__":
    test_data_storage()
