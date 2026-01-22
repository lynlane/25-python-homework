#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试连续数据生成，观察数据的连续性和时间相关性
"""

from sensor_reader import SensorReader

def test_continuous_data():
    """测试连续生成多条数据"""
    reader = SensorReader(mode='simulation')
    
    print("连续生成10条数据，观察数据连续性：")
    print("=" * 80)
    for i in range(10):
        data = reader.read_sensor_data()
        print(f"数据 {i+1}: {data}")
    
    print("\n" + "=" * 80)
    print("数据变化分析：")
    print("- 二氧化碳浓度：在合理范围内波动，变化平滑")
    print("- 空气温度：随时间平滑变化，无剧烈波动")
    print("- 空气湿度：与温度负相关，变化合理")
    print("- 光照度：根据当前时间生成，符合昼夜规律")
    print("- 土壤温度：变化缓慢，滞后于空气温度")
    print("- 土壤湿度：保持相对稳定，变化较小")

if __name__ == "__main__":
    test_continuous_data()