#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
传感器初始化脚本
功能：为每个大棚添加默认传感器配置
"""

from flask_models import app, db, Greenhouse, Sensor

# 默认传感器配置
DEFAULT_SENSORS = [
    {
        "name": "空气温度传感器",
        "sensor_type": "空气温度传感器",
        "position": "大棚中央",
        "alert_threshold": 35.0,
        "status": 1  # 默认为开启
    },
    {
        "name": "空气湿度传感器",
        "sensor_type": "空气湿度传感器",
        "position": "大棚中央",
        "alert_threshold": 90.0,
        "status": 1
    },
    {
        "name": "二氧化碳浓度传感器",
        "sensor_type": "二氧化碳浓度传感器",
        "position": "大棚中央",
        "alert_threshold": 1000.0,
        "status": 1
    },
    {
        "name": "光照传感器",
        "sensor_type": "光照传感器",
        "position": "大棚顶部",
        "alert_threshold": 100.0,
        "status": 1
    },
    {
        "name": "土壤温度传感器",
        "sensor_type": "土壤温度传感器",
        "position": "土壤表层",
        "alert_threshold": 30.0,
        "status": 1
    },
    {
        "name": "土壤湿度传感器",
        "sensor_type": "土壤湿度传感器",
        "position": "土壤表层",
        "alert_threshold": 80.0,
        "status": 1
    }
]

def init_sensors():
    """
    初始化传感器配置
    为每个大棚添加默认传感器
    """
    with app.app_context():
        try:
            # 获取所有大棚
            greenhouses = Greenhouse.query.all()
            print(f"找到 {len(greenhouses)} 个大棚")
            
            for greenhouse in greenhouses:
                print(f"\n处理大棚: {greenhouse.name} (ID: {greenhouse.id})")
                
                # 检查是否已存在传感器
                existing_sensors = Sensor.query.filter_by(greenhouse_id=greenhouse.id).all()
                if existing_sensors:
                    print(f"大棚已有 {len(existing_sensors)} 个传感器，跳过初始化")
                    continue
                
                # 添加默认传感器
                for sensor_config in DEFAULT_SENSORS:
                    sensor = Sensor(
                        name=sensor_config["name"],
                        sensor_type=sensor_config["sensor_type"],
                        position=sensor_config["position"],
                        greenhouse_id=greenhouse.id,
                        alert_threshold=sensor_config["alert_threshold"],
                        status=sensor_config["status"]
                    )
                    db.session.add(sensor)
                    print(f"添加传感器: {sensor_config['name']}")
                
                # 提交事务
                db.session.commit()
                print(f"大棚 {greenhouse.name} 传感器初始化完成")
            
            print("\n传感器初始化完成！")
        except Exception as e:
            print(f"初始化传感器时出错: {str(e)}")
            db.session.rollback()

if __name__ == "__main__":
    init_sensors()
