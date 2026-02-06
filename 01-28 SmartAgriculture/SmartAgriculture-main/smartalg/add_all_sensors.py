#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为默认大棚添加所有六项传感器
功能：为默认大棚（ID: 1）添加完整的传感器配置
"""

from flask_models import app, db, Greenhouse, Sensor

# 默认大棚ID
DEFAULT_GREENHOUSE_ID = 1

# 传感器配置
SENSORS_TO_ADD = [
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

def add_all_sensors():
    """
    为默认大棚添加所有六项传感器
    """
    with app.app_context():
        try:
            # 检查默认大棚是否存在
            greenhouse = Greenhouse.query.get(DEFAULT_GREENHOUSE_ID)
            if not greenhouse:
                print(f"默认大棚（ID: {DEFAULT_GREENHOUSE_ID}）不存在")
                return
            
            print(f"为默认大棚 '{greenhouse.name}' (ID: {DEFAULT_GREENHOUSE_ID}) 添加传感器")
            
            # 遍历传感器配置
            for sensor_config in SENSORS_TO_ADD:
                # 检查传感器是否已存在
                existing_sensor = Sensor.query.filter_by(
                    greenhouse_id=DEFAULT_GREENHOUSE_ID,
                    sensor_type=sensor_config["sensor_type"]
                ).first()
                
                if existing_sensor:
                    print(f"{sensor_config['sensor_type']} 已存在，跳过")
                    continue
                
                # 添加传感器
                sensor = Sensor(
                    name=sensor_config["name"],
                    sensor_type=sensor_config["sensor_type"],
                    position=sensor_config["position"],
                    greenhouse_id=DEFAULT_GREENHOUSE_ID,
                    alert_threshold=sensor_config["alert_threshold"],
                    status=sensor_config["status"]
                )
                db.session.add(sensor)
                print(f"添加传感器: {sensor_config['name']}")
            
            # 提交事务
            db.session.commit()
            print("\n所有传感器添加完成！")
            
            # 检查最终结果
            final_sensors = Sensor.query.filter_by(greenhouse_id=DEFAULT_GREENHOUSE_ID).all()
            print(f"\n默认大棚现在共有 {len(final_sensors)} 个传感器:")
            for sensor in final_sensors:
                print(f"- {sensor.name} (类型: {sensor.sensor_type}, 状态: {'开启' if sensor.status == 1 else '关闭'})")
                
        except Exception as e:
            print(f"添加传感器时出错: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass

if __name__ == "__main__":
    add_all_sensors()
