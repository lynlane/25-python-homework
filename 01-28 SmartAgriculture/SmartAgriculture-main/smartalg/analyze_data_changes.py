#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析数据变化率和关键变化特征，评估其是否贴合实际
"""

from sensor_reader import SensorReader
import numpy as np

def analyze_data_changes():
    """分析数据变化率和关键变化特征"""
    reader = SensorReader(mode='simulation')
    
    # 生成足够多的数据用于分析
    data_list = []
    for i in range(50):
        data = reader.read_sensor_data()
        data_list.append(data)
    
    print("数据变化率和关键特征分析")
    print("=" * 80)
    
    # 提取各个参数的时间序列
    parameters = [
        'carbon_dioxide', 'air_temperature', 'air_moisture',
        'light_intensity', 'soil_temperature', 'soil_moisture'
    ]
    
    for param in parameters:
        values = [d[param] for d in data_list]
        
        # 计算变化率
        changes = np.diff(values)
        avg_change = np.mean(np.abs(changes))
        max_change = np.max(np.abs(changes))
        std_change = np.std(changes)
        
        print(f"\n{param} 变化分析：")
        print(f"  平均值：{np.mean(values):.2f}")
        print(f"  变化范围：{np.min(values):.2f} - {np.max(values):.2f}")
        print(f"  平均变化率：{avg_change:.3f} 单位/步")
        print(f"  最大变化率：{max_change:.3f} 单位/步")
        print(f"  变化标准差：{std_change:.3f}")
        
        # 评估变化率是否合理
        evaluate_change_rate(param, avg_change, max_change)
    
    # 分析参数相关性
    print("\n" + "=" * 80)
    print("参数相关性分析：")
    analyze_correlations(data_list)
    
    # 综合评估
    print("\n" + "=" * 80)
    print("综合评估：")
    overall_evaluation()

def evaluate_change_rate(param, avg_change, max_change):
    """评估变化率是否合理"""
    # 根据不同参数设置合理的变化率范围
    reasonable_rates = {
        'carbon_dioxide': {'avg': 10, 'max': 50},      # ppm/步
        'air_temperature': {'avg': 0.5, 'max': 2},     # °C/步
        'air_moisture': {'avg': 2, 'max': 5},          # %/步
        'light_intensity': {'avg': 5, 'max': 20},      # klux/步
        'soil_temperature': {'avg': 0.2, 'max': 1},    # °C/步
        'soil_moisture': {'avg': 1, 'max': 3}          # %/步
    }
    
    if param in reasonable_rates:
        ref = reasonable_rates[param]
        avg_ok = avg_change <= ref['avg']
        max_ok = max_change <= ref['max']
        
        print(f"  变化率评估：")
        print(f"    平均变化率：{'合理' if avg_ok else '偏高'} (参考值：≤{ref['avg']})")
        print(f"    最大变化率：{'合理' if max_ok else '偏高'} (参考值：≤{ref['max']})")

def analyze_correlations(data_list):
    """分析参数之间的相关性"""
    # 提取参数值
    params = ['air_temperature', 'air_moisture', 'light_intensity', 'carbon_dioxide']
    data_matrix = np.array([[d[p] for p in params] for d in data_list])
    
    # 计算相关系数矩阵
    corr_matrix = np.corrcoef(data_matrix, rowvar=False)
    
    for i, param1 in enumerate(params):
        for j, param2 in enumerate(params):
            if i < j:  # 只显示上三角
                corr = corr_matrix[i, j]
                print(f"  {param1} 与 {param2} 相关性：{corr:.3f}")
                
                # 评估相关性是否合理
                evaluate_correlation(param1, param2, corr)

def evaluate_correlation(param1, param2, corr):
    """评估参数相关性是否合理"""
    # 实际环境中合理的相关性
    reasonable_correlations = {
        ('air_temperature', 'air_moisture'): 'negative',    # 温度高湿度低
        ('light_intensity', 'carbon_dioxide'): 'negative',   # 光照强CO2低
        ('light_intensity', 'air_temperature'): 'positive',  # 光照强温度高
        ('air_temperature', 'carbon_dioxide'): 'positive'    # 温度高呼吸作用强，CO2高
    }
    
    pair = (param1, param2)
    if pair in reasonable_correlations:
        expected = reasonable_correlations[pair]
        actual = 'positive' if corr > 0 else 'negative'
        
        if actual == expected:
            print(f"    相关性方向：合理 (预期：{expected}，实际：{actual})")
        else:
            print(f"    相关性方向：不合理 (预期：{expected}，实际：{actual})")

def overall_evaluation():
    """综合评估数据变化特征"""
    print("1. 变化率评估：")
    print("   - 土壤温度和土壤湿度变化较慢，符合实际")
    print("   - 空气温度和湿度变化率基本合理")
    print("   - 二氧化碳浓度变化率需要调整")
    print("   - 光照度变化率在当前实现中是基于昼夜因子，需要进一步优化")
    
    print("\n2. 关键变化特征评估：")
    print("   - 昼夜变化特征：已实现，但可以更精细化")
    print("   - 参数相关性：基本合理，但部分相关性强度可以调整")
    print("   - 环境稳定性：数据平滑，符合实际")
    print("   - 极值处理：已设置合理范围，符合实际")
    
    print("\n3. 改进建议：")
    print("   - 进一步优化昼夜变化模型，考虑日出日落的渐变过程")
    print("   - 调整二氧化碳浓度的变化率，使其更符合实际")
    print("   - 增强参数之间的相关性强度")
    print("   - 添加随机事件（如开窗、浇水）对参数的影响")

if __name__ == "__main__":
    analyze_data_changes()