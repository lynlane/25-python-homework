#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成大量数据点，分析长期变化趋势和相关性
"""

from sensor_reader import SensorReader
import numpy as np

def test_long_term_data():
    """生成1000个数据点，分析长期变化趋势和相关性"""
    reader = SensorReader(mode='simulation')
    
    print("生成1000个数据点，分析长期变化趋势和相关性")
    print("=" * 80)
    
    # 存储所有数据
    all_data = []
    
    for i in range(1000):
        data = reader.read_sensor_data()
        all_data.append(data)
        
        # 每100个数据点显示一次进度
        if (i + 1) % 100 == 0:
            print(f"已生成 {i + 1} 个数据点")
    
    print("\n" + "=" * 80)
    print("长期变化趋势分析：")
    
    # 提取各个参数的时间序列
    parameters = [
        'carbon_dioxide', 'air_temperature', 'air_moisture',
        'light_intensity', 'soil_temperature', 'soil_moisture'
    ]
    
    for param in parameters:
        values = [d[param] for d in all_data]
        
        # 计算变化率
        changes = np.diff(values)
        avg_change = np.mean(np.abs(changes))
        max_change = np.max(np.abs(changes))
        std_change = np.std(changes)
        
        print(f"\n{param} 长期变化分析：")
        print(f"  平均值：{np.mean(values):.2f}")
        print(f"  变化范围：{np.min(values):.2f} - {np.max(values):.2f}")
        print(f"  平均变化率：{avg_change:.3f} 单位/步")
        print(f"  最大变化率：{max_change:.3f} 单位/步")
        print(f"  变化标准差：{std_change:.3f}")
    
    print("\n" + "=" * 80)
    print("长期相关性分析：")
    
    # 分析参数相关性
    params = ['air_temperature', 'air_moisture', 'light_intensity', 'carbon_dioxide']
    data_matrix = np.array([[d[p] for p in params] for d in all_data])
    
    # 计算相关系数矩阵
    corr_matrix = np.corrcoef(data_matrix, rowvar=False)
    
    print("参数相关系数矩阵：")
    print("   ", end="")
    for p in params:
        print(f"{p:<15}", end="")
    print()
    
    for i, param1 in enumerate(params):
        print(f"{param1:<15}", end="")
        for j, param2 in enumerate(params):
            corr = corr_matrix[i, j]
            print(f"{corr:15.3f}", end="")
        print()
    
    # 评估关键相关性
    print("\n关键相关性评估：")
    evaluate_key_correlations(corr_matrix, params)

def evaluate_key_correlations(corr_matrix, params):
    """评估关键相关性是否合理"""
    # 定义关键相关性对
    key_correlations = [
        ('air_temperature', 'air_moisture', 'negative', '温度与湿度应负相关'),
        ('light_intensity', 'carbon_dioxide', 'negative', '光照与CO2应负相关'),
        ('light_intensity', 'air_temperature', 'positive', '光照与温度应正相关'),
        ('air_temperature', 'carbon_dioxide', 'positive', '温度与CO2应正相关')
    ]
    
    for param1, param2, expected_dir, description in key_correlations:
        i = params.index(param1)
        j = params.index(param2)
        corr = corr_matrix[i, j]
        
        actual_dir = 'positive' if corr > 0 else 'negative'
        status = "✅ 合理" if actual_dir == expected_dir else "❌ 不合理"
        
        print(f"  {description}：")
        print(f"    {param1} 与 {param2} 相关性：{corr:.3f}")
        print(f"    预期方向：{expected_dir}，实际方向：{actual_dir}")
        print(f"    评估结果：{status}")

if __name__ == "__main__":
    test_long_term_data()