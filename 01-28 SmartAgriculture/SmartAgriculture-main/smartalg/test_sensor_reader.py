#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试传感器数据生成逻辑
"""

from sensor_reader import SensorReader, random_generate_data
import datetime

def main():
    """
    主函数，测试传感器数据生成
    """
    print("测试传感器数据生成逻辑...")
    
    # 1. 测试random_generate_data函数
    print("\n1. 测试random_generate_data函数:")
    # 生成不同时间点的数据
    test_times = [
        datetime.datetime(2026, 1, 8, 12, 0),  # 中午
        datetime.datetime(2026, 1, 8, 0, 0),   # 午夜
        datetime.datetime(2026, 7, 8, 12, 0),  # 夏季中午
        datetime.datetime(2026, 12, 8, 12, 0), # 冬季中午
    ]
    
    for dt in test_times:
        data = random_generate_data(dt=dt)
        print(f"时间: {dt}, 温度: {data['air_temperature']}, 湿度: {data['air_moisture']}, 光照: {data['light_intensity']}, CO2: {data['carbon_dioxide']}")
    
    # 2. 测试SensorReader.read_sensor_data方法
    print("\n2. 测试SensorReader.read_sensor_data方法:")
    reader = SensorReader(mode='simulation')
    
    # 设置起始时间
    reader.current_time = datetime.datetime(2026, 1, 8, 12, 0)
    
    # 读取5次数据
    for i in range(5):
        data = reader.read_sensor_data()
        print(f"读取第{i+1}次: 温度: {data['air_temperature']}, 湿度: {data['air_moisture']}, 光照: {data['light_intensity']}, CO2: {data['carbon_dioxide']}")
    
    # 3. 验证两者生成规则是否一致
    print("\n3. 验证两者生成规则是否一致:")
    # 使用相同时间，分别调用两个方法生成数据
    test_dt = datetime.datetime(2026, 1, 8, 14, 0)
    
    # 使用random_generate_data
    data1 = random_generate_data(dt=test_dt)
    
    # 使用SensorReader
    reader.current_time = test_dt
    data2 = reader.read_sensor_data()
    
    print(f"相同时间 {test_dt} 生成的数据:")
    print(f"random_generate_data: 温度: {data1['air_temperature']}, 湿度: {data1['air_moisture']}, 光照: {data1['light_intensity']}, CO2: {data1['carbon_dioxide']}")
    print(f"SensorReader.read_sensor_data: 温度: {data2['air_temperature']}, 湿度: {data2['air_moisture']}, 光照: {data2['light_intensity']}, CO2: {data2['carbon_dioxide']}")
    
    # 检查是否使用了相同的生成规则
    # 由于存在随机因素，数据不会完全相同，但应该具有相似的特征
    temp_diff = abs(data1['air_temperature'] - data2['air_temperature'])
    hum_diff = abs(data1['air_moisture'] - data2['air_moisture'])
    light_diff = abs(data1['light_intensity'] - data2['light_intensity'])
    co2_diff = abs(data1['carbon_dioxide'] - data2['carbon_dioxide'])
    
    print(f"\n数据差异:")
    print(f"温度差异: {temp_diff:.2f}°C, 湿度差异: {hum_diff:.2f}%, 光照差异: {light_diff:.2f}klux, CO2差异: {co2_diff}ppm")
    
    # 如果差异在合理范围内，说明使用了相同的生成规则
    if temp_diff < 5 and hum_diff < 10 and light_diff < 20 and co2_diff < 100:
        print("✅ 验证通过：两者使用了相同的生成规则！")
    else:
        print("❌ 验证失败：两者生成规则不一致！")

if __name__ == "__main__":
    main()
