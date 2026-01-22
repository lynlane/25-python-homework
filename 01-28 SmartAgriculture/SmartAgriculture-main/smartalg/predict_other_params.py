#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预测其他参数（土壤温度、二氧化碳浓度、土壤湿度）的数据生成模块
基于原始公式，不带噪声项和动量项
"""

import math
from datetime import datetime, timedelta


def predict_other_parameters(greenhouse_id, last_timestamp, target_time, smooth_method=None, smooth_params=None):
    """
    预测其他参数（土壤温度、二氧化碳浓度、土壤湿度）的数据
    基于原始公式，不带噪声项和动量项
    
    Args:
        greenhouse_id: 温室ID
        last_timestamp: 最后一条真实数据的时间戳（字符串格式：YYYY-MM-DD HH:MM:SS）
        target_time: 目标预测时间（字符串格式：YYYY-MM-DD HH:MM）
        smooth_method: 平滑方法（未使用）
        smooth_params: 平滑参数（未使用）
    
    Returns:
        list: 包含预测数据的列表，每个元素是一个字典
    """
    # 将时间字符串转换为datetime对象
    last_dt = datetime.strptime(last_timestamp, '%Y-%m-%d %H:%M:%S')
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M')
    
    # 计算预测步数（每10分钟一个数据点）
    time_diff = target_dt - last_dt
    total_minutes = int(time_diff.total_seconds() / 60)
    steps = math.ceil(total_minutes / 10)
    
    # 生成预测数据
    predicted_data = []
    
    for step in range(1, steps + 1):
        # 计算当前预测时间点
        current_dt = last_dt + timedelta(minutes=step * 10)
        
        year = current_dt.year
        month = current_dt.month
        day = current_dt.day
        hour = current_dt.hour
        minute = current_dt.minute
        
        # 计算一天中的分钟数，范围0-1439
        total_minutes = hour * 60 + minute
        
        # 计算一年中的天数，范围0-365
        day_of_year = (current_dt - datetime(year, 1, 1)).days
        days_in_year = 365
        
        # 1. 计算标准温度变化：双重正弦波（昼夜+四季）
        # 1.1 昼夜正弦波：周期24小时
        diurnal_amplitude = 5.0  # 振幅5度，总差异10度
        diurnal_midline = 20.0
        diurnal_phase = 2 * math.pi * total_minutes / 1440 - math.pi / 6  # 相位偏移π/6，使最高温出现在14点
        diurnal_temp = diurnal_midline + diurnal_amplitude * math.sin(diurnal_phase)
        
        # 1.2 四季正弦波：周期365天
        seasonal_amplitude = 5.0  # 振幅5度，总差异10度
        seasonal_midline = 20.0
        seasonal_phase = 2 * math.pi * day_of_year / days_in_year - math.pi / 2  # 相位偏移π/2，使最高温出现在7月
        seasonal_temp = seasonal_midline + seasonal_amplitude * math.sin(seasonal_phase)
        
        # 1.3 标准温度：昼夜+四季
        air_temperature = diurnal_temp + seasonal_temp - seasonal_midline  # 减去一个中线，避免叠加
        air_temperature = round(air_temperature, 1)
        
        # 2. 光照强度：按真实关系换算
        # 计算日出日落时间（简化版）
        seasonal_factor = math.sin(seasonal_phase)  # 范围[-1, 1]
        base_sunrise = 6.0
        base_sunset = 18.0
        sunrise = base_sunrise - 1.5 * seasonal_factor
        sunset = base_sunset + 1.5 * seasonal_factor
        
        # 日照时数
        day_length = sunset - sunrise
        
        # 光照强度：白天根据太阳高度角变化，夜晚接近0
        if sunrise <= hour < sunset:  # 白天
            day_minutes = hour + minute / 60
            sun_angle = math.pi * (day_minutes - sunrise) / day_length
            max_light = 80 + 20 * seasonal_factor  # 夏季100，冬季60
            light_intensity = max_light * math.sin(sun_angle)
            light_intensity = max(0, min(max_light, light_intensity))
        else:  # 夜晚
            light_intensity = 0.5  # 夜晚固定值，不带随机波动
        light_intensity = round(light_intensity, 1)
        
        # 3. 二氧化碳浓度：与光照强度相关，不带噪声项
        base_co2 = 450.0
        normalized_light = min(light_intensity / 100.0, 1.0)
        co2 = base_co2 + 120.0 * (1 - normalized_light)
        carbon_dioxide = int(round(co2))
        
        # 4. 土壤温度：与空气温度相关，不带噪声项
        # 取固定值，比空气温度低2度
        soil_temperature = air_temperature - 2.0
        soil_temperature = round(soil_temperature, 1)
        
        # 5. 土壤湿度：固定值，不带随机波动
        soil_moisture = 40.0
        
        # 构建预测数据字典
        predicted_data.append({
            "dt": current_dt.strftime('%Y-%m-%d %H:%M:%S'),
            "air_temperature": air_temperature,
            "air_moisture": None,  # 由GRU模型预测
            "light_intensity": light_intensity,
            "carbon_dioxide": carbon_dioxide,
            "soil_temperature": soil_temperature,
            "soil_moisture": soil_moisture
        })
    
    return predicted_data
