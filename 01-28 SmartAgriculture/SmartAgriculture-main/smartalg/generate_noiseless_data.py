#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成无噪声的训练数据
使用双重正弦波（昼夜+四季）生成30天的连贯无噪声数据
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate_noiseless_data(start_date, days=30, interval_minutes=10):
    """
    生成无噪声的传感器数据
    
    Args:
        start_date: 起始日期，datetime对象
        days: 生成天数，默认为30天
        interval_minutes: 数据间隔，默认为10分钟
        
    Returns:
        pd.DataFrame: 包含无噪声传感器数据的DataFrame
    """
    # 计算总数据点数
    total_points = (days * 24 * 60) // interval_minutes
    
    # 生成时间序列
    timestamps = [start_date + timedelta(minutes=i*interval_minutes) for i in range(total_points)]
    
    # 初始化数据数组
    data = []
    
    for dt in timestamps:
        year = dt.year
        month = dt.month
        day = dt.day
        hour = dt.hour
        minute = dt.minute
        
        # 计算一天中的分钟数，范围0-1439
        total_minutes = hour * 60 + minute
        
        # 计算一年中的天数，范围0-365
        # 简化计算，忽略闰年
        days_in_year = 365
        day_of_year = (dt - datetime(year, 1, 1)).days
        
        # 1. 标准温度变化：双重正弦波（昼夜+四季）
        # 1.1 昼夜正弦波：周期24小时
        diurnal_amplitude = 5.0  # 振幅5度，总差异10度
        diurnal_midline = 20.0
        # 计算昼夜相位，使最高温出现在下午2点左右
        diurnal_phase = 2 * np.pi * total_minutes / 1440 - np.pi / 6  # 相位偏移π/6，使最高温出现在14点
        diurnal_temp = diurnal_midline + diurnal_amplitude * np.sin(diurnal_phase)
        
        # 1.2 四季正弦波：周期365天
        seasonal_amplitude = 5.0  # 振幅5度，总差异10度
        seasonal_midline = 20.0
        # 计算四季相位，使夏季出现在6-8月
        seasonal_phase = 2 * np.pi * day_of_year / days_in_year - np.pi / 2  # 相位偏移π/2，使最高温出现在7月
        seasonal_temp = seasonal_midline + seasonal_amplitude * np.sin(seasonal_phase)
        
        # 1.3 标准温度：昼夜+四季（去掉随机噪声和引力项）
        air_temperature = diurnal_temp + seasonal_temp - seasonal_midline  # 减去一个中线，避免叠加
        air_temperature = round(air_temperature, 1)
        
        # 2. 光照强度：按真实关系换算（去掉随机噪声）
        # 基于季节调整日出日落时间
        seasonal_factor = np.sin(seasonal_phase)  # 范围[-1, 1]
        # 基础日出日落时间（春秋分）
        base_sunrise = 6.0
        base_sunset = 18.0
        # 季节调整：±1.5小时
        sunrise = base_sunrise - 1.5 * seasonal_factor
        sunset = base_sunset + 1.5 * seasonal_factor
        
        # 计算日照时数
        day_length = sunset - sunrise
        
        # 光照强度：白天根据太阳高度角变化，夜晚接近0
        if sunrise <= hour < sunset:  # 白天
            # 计算太阳高度角对应的光照强度
            day_minutes = hour + minute / 60
            sun_angle = np.pi * (day_minutes - sunrise) / day_length
            # 真实光照强度范围：0-100 klux
            # 最大值根据季节调整，夏季更强
            max_light = 80 + 20 * seasonal_factor  # 夏季100，冬季60
            light_intensity = max_light * np.sin(sun_angle)
            light_intensity = max(0, min(max_light, light_intensity))
        else:  # 夜晚
            # 夜晚光照强度：0
            light_intensity = 0.0
        light_intensity = round(light_intensity, 1)
        
        # 3. 二氧化碳浓度：与光照强度相关（去掉随机噪声）
        base_co2 = 450.0
        # 光照强度归一化到0-1
        normalized_light = min(light_intensity / 100.0, 1.0)
        # CO2浓度范围：380-500 ppm
        co2_variation = 120.0 * (1 - normalized_light)
        carbon_dioxide = base_co2 + co2_variation
        carbon_dioxide = int(round(carbon_dioxide))
        
        # 4. 空气湿度：与温度和光照相关（去掉随机噪声）
        # 基础湿度：60%
        base_humidity = 60.0
        # 温度影响：每度温度变化影响-0.5%湿度
        temp_effect = -0.5 * (air_temperature - 20)
        # 光照影响：每10 klux影响-1%湿度
        light_effect = -0.1 * light_intensity
        # 计算湿度
        air_moisture = base_humidity + temp_effect + light_effect
        # 限制范围：40%-85%
        air_moisture = max(40.0, min(85.0, air_moisture))
        air_moisture = round(air_moisture, 1)
        
        # 5. 土壤温度：与空气温度相关，变化缓慢（去掉随机噪声）
        soil_temperature = air_temperature - 2.0  # 固定滞后2度
        soil_temperature = round(soil_temperature, 1)
        
        # 6. 土壤湿度：固定值（去掉随机噪声）
        soil_moisture = 40.0
        
        # 添加到数据列表
        data.append({
            'timestamp': dt,
            'carbon_dioxide': carbon_dioxide,
            'air_temperature': air_temperature,
            'air_moisture': air_moisture,
            'light_intensity': light_intensity,
            'soil_temperature': soil_temperature,
            'soil_moisture': soil_moisture
        })
    
    # 转换为DataFrame
    df = pd.DataFrame(data)
    return df


def time_encoding(dt):
    """
    时间编码函数，将datetime对象编码为两个通道：昼夜和四季
    
    Args:
        dt: datetime对象
        
    Returns:
        tuple: (昼夜编码, 四季编码)，范围均为[-1, 1]
    """
    # 1. 昼夜编码：sin(2π * 分钟数/1440)
    total_minutes = dt.hour * 60 + dt.minute
    day_night = np.sin(2 * np.pi * total_minutes / 1440)
    
    # 2. 四季编码：sin(2π * 天数/365)
    day_of_year = dt.timetuple().tm_yday
    season = np.sin(2 * np.pi * day_of_year / 365)
    
    return day_night, season


if __name__ == "__main__":
    # 生成30天的无噪声数据，从2023年1月1日开始
    start_date = datetime(2023, 1, 1, 0, 0, 0)
    df = generate_noiseless_data(start_date, days=30, interval_minutes=10)
    
    # 保存数据到CSV文件
    df.to_csv('noiseless_training_data.csv', index=False)
    print(f"生成了{len(df)}条无噪声数据，保存到noiseless_training_data.csv")
    print(df.head())
