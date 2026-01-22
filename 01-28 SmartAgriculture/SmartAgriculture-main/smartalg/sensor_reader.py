#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
传感器数据读取模块
负责从传感器读取数据并转换为统一格式
"""

import random
import datetime
import numpy as np
import pandas as pd


class SensorReader:
    """
    传感器数据读取器
    支持从真实传感器或模拟数据源读取数据
    基于物理规律和季节/昼夜变化生成真实数据
    """
    
    def __init__(self, mode='simulation'):
        """
        初始化传感器读取器
        
        Args:
            mode: 读取模式，可选值：
                - 'simulation': 模拟数据模式（默认）
                - 'real': 真实传感器模式
        """
        self.mode = mode
        self.rng = np.random.default_rng(42)  # 固定种子，保证可重现性
        self.start_date = datetime.datetime.now() - datetime.timedelta(hours=24)  # 从24小时前开始
        self.current_time = self.start_date
        self.df = None
        self.data_index = 0
        
        # 生成初始数据
        self._generate_initial_data()
    
    def _generate_initial_data(self):
        """
        生成初始的24小时数据
        """
        # 生成24小时的小时级数据
        periods = 24
        self.df = self._generate_env_timeseries(
            start=self.start_date,
            periods=periods,
            freq='h'
        )
    
    def _generate_env_timeseries(self, start, periods, freq):
        """
        生成包含环境变量的时间序列数据
        基于物理规律和季节/昼夜变化
        
        Args:
            start: 起始时间
            periods: 数据点数量
            freq: 时间频率
        
        Returns:
            pd.DataFrame: 包含环境数据的DataFrame
        """
        idx = pd.date_range(start=start, periods=periods, freq=freq)
        df = pd.DataFrame(index=idx)

        # 1) 四季（春夏秋冬）按月份分组，设定基线与日振幅因子
        month = df.index.month
        season = np.where(month.isin([12,1,2]), "winter",
                 np.where(month.isin([3,4,5]), "spring",
                 np.where(month.isin([6,7,8]), "summer", "autumn")))
        season = pd.Series(season, index=df.index)

        # 基线与振幅参数（可根据地区调整）
        T_base_map = {"winter": 5.0, "spring": 15.0, "summer": 28.0, "autumn": 12.0}    # ℃
        T_amp_map  = {"winter": 6.0, "spring": 8.,  "summer": 12.0, "autumn": 8.0}     # 日振幅
        L_amp_map  = {"winter": 0.6, "spring": 0.9,  "summer": 1.0,  "autumn": 0.8}     # 光照振幅归一因子
        daylen_map = {"winter": (7.5, 17.5), "spring": (6.5, 18.5), "summer": (5.5, 19.5), "autumn": (6.5, 18.0)}  # 日出/日落小时

        T_base = season.map(T_base_map).to_numpy()
        T_amp  = season.map(T_amp_map).to_numpy()
        L_amp  = season.map(L_amp_map).to_numpy()

        # 2) 光照度：按季节日出/日落做近似正弦包络 + 云影噪声
        hours = df.index.hour.to_numpy().astype(float)
        sr = season.map(lambda s: daylen_map[s][0]).to_numpy()  # sunrise hour
        ss = season.map(lambda s: daylen_map[s][1]).to_numpy()  # sunset hour
        dayspan = np.maximum(ss - sr, 1.0)
        # 昼间归一化相位 [0, π]，夜间为 0
        phase = np.clip((hours - sr) / dayspan, 0, 1) * np.pi
        L_norm = np.sin(phase)  # 白天正弦，夜间为 0
        # 云影/短时变动
        cloud_std = 0.1
        L_norm = np.clip(L_norm + self.rng.normal(0, cloud_std, size=periods), 0, None)
        # Lux 峰值：夏季晴天近 80k，冬季 40k 左右，乘季节因子
        lux = (40000 + 40000 * L_amp) * L_norm

        # 3) 空气温度：季节基线 + 与光照耦合的日振幅 + 噪声
        noise_std = 0.5
        air_temp = T_base + T_amp * L_norm + self.rng.normal(0, noise_std, size=periods)

        # 4) 露点与相对湿度：用季节露点差近似（夏季更干，冬季更湿）
        dew_diff_map = {"winter": 2.0, "spring": 5.0, "summer": 8.0, "autumn": 4.0}  # T - Tdew值
        T_dew = air_temp - season.map(dew_diff_map).to_numpy()

        def es(Tc):
            return 6.112 * np.exp((17.67 * Tc) / (Tc + 243.5))  # hPa
        RH = 100.0 * np.clip(es(T_dew) / es(air_temp), 0.01, 1.2)  # 限幅到 120% 以防数值异常
        RH = np.clip(RH, 20, 100)

        # 5) CO2：温室模式按占用与通风
        base = 450.0
        co2 = np.full(periods, base)
        occ = ((hours >= 8) & (hours <= 18)).astype(float)
        vent_rate = 0.15
        # 白天缓慢升至 850-1000 ppm，再随通风回落
        target = base + 500*occ + 200*L_norm  # 光合施放时再加一点
        for t in range(1, periods):
            co2[t] = co2[t-1] + 0.2*(target[t] - co2[t-1]) - vent_rate*(co2[t-1]-base)
        co2 += self.rng.normal(0, 10.0, size=periods)

        # 6) 土壤温度：低通 + 相位滞后（热扩散近似）
        depth_m = 0.10
        # 皮厚 δ ~ 0.16 m（典型），相位滞后（小时）= (z/δ) / (2π/24)
        delta = 0.166
        lag_hours = int(np.round((depth_m / delta) / (2*np.pi/24.0)))
        kappa = 0.15  # 滤波强度
        soil_temp = np.zeros(periods)
        for t in range(periods):
            src_t = max(0, t - lag_hours)
            soil_temp[t] = (soil_temp[t-1] if t>0 else T_base[0]) + kappa*(air_temp[src_t] - (soil_temp[t-1] if t>0 else T_base[0]))
        # 轻平滑
        soil_temp = pd.Series(soil_temp).rolling(3, min_periods=1).mean().to_numpy()

        # 7) 土壤湿度：水量收支（事件上升 + 蒸散下降）
        vwc = np.zeros(periods)
        vwc[0] = 0.28
        # 蒸散系数：与光照和 VPD 成比例
        vpd = es(air_temp) * (1 - RH/100.0)  # hPa
        et_coeff = 1.5e-4  # 将 hPa 与光照映射到 VWC/h 的系数（经验合成）
        # 灌溉/降雨事件（mm）转化为 VWC 增量的简化系数
        mm2vwc = 2.0e-3  # 每 mm 降水对应 VWC 增量，取决于根层厚度与孔隙度
        irr = np.zeros(periods)
        # 白天事件更可能发生（管理/对流降雨），随机强度
        dayflag = ((hours >= 7) & (hours <= 20)).astype(float)
        irr_prob_day = 0.4
        irr_events = self.rng.random(periods) < (irr_prob_day*dayflag + 0.05*(1-dayflag))
        irr_mean_mm = 4.0
        irr_amount = self.rng.gamma(shape=1.5, scale=irr_mean_mm, size=periods)  # mm
        irr = irr_events * irr_amount

        for t in range(1, periods):
            et = et_coeff * (vpd[t] * (0.5 + 0.5 * L_norm[t]))  # 夜间蒸散减半
            vwc[t] = np.clip(vwc[t-1] + irr[t]*mm2vwc - et, 0.05, 0.50)

        # 输出
        df["air_temp_C"] = air_temp
        df["air_rh_pct"] = RH
        df["co2_ppm"] = co2
        df["lux"] = lux
        df["soil_temp_C"] = soil_temp
        df["soil_moisture_vwc"] = vwc
        return df
    
    def read_sensor_data(self, greenhouse_id=None):
        """
        读取传感器数据
        
        Args:
            greenhouse_id: 温室ID
            
        Returns:
            dict: 传感器数据，包含以下字段：
                - carbon_dioxide: 二氧化碳浓度 (ppm)
                - air_temperature: 空气温度 (°C)
                - air_moisture: 空气湿度 (%)
                - light_intensity: 光照度 (klux)
                - soil_temperature: 土壤温度 (°C)
                - soil_moisture: 土壤湿度 (%)
        """
        if self.mode == 'simulation':
            # 使用改进后的random_generate_data函数生成数据，确保与历史生成规则一致
            data = random_generate_data(dt=self.current_time)
            
            # 更新时间
            # 根据实际情况调整时间间隔，这里假设每次读取间隔5分钟
            self.current_time += datetime.timedelta(minutes=5)
            
            return data
        elif self.mode == 'real':
            # 真实传感器模式，预留接口
            print(f"警告：真实传感器模式未实现，将使用模拟数据，温室ID: {greenhouse_id}")
            return self.read_sensor_data(greenhouse_id)
        else:
            raise ValueError(f"不支持的读取模式: {self.mode}")
    def convert_data_format(self, raw_data):
        """
        转换数据格式为数据库存储格式
        
        Args:
            raw_data: 原始传感器数据
            
        Returns:
            dict: 转换后的数据库存储格式
        """
        # 在这里可以添加数据格式转换逻辑
        # 目前直接返回原始数据，因为已经符合数据库格式
        return raw_data


def random_generate_data(dt=None):
    """
    生成随机传感器数据（兼容原有代码）
    
    Args:
        dt: 数据对应的时间（datetime对象），如果为None则使用当前时间
    
    Returns:
        dict: 随机传感器数据
    """
    import random
    import datetime
    import math
    
    # 如果没有提供时间，则使用当前时间
    if dt is None:
        dt = datetime.datetime.now()
    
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
    day_of_year = (dt - datetime.datetime(year, 1, 1)).days
    
    # 1. 标准温度变化：双重正弦波（昼夜+四季）
    # 1.1 昼夜正弦波：周期24小时
    # 最高最低差10度，中线20度
    diurnal_amplitude = 5.0  # 振幅5度，总差异10度
    diurnal_midline = 20.0
    # 计算昼夜相位，使最高温出现在下午2点左右
    diurnal_phase = 2 * math.pi * total_minutes / 1440 - math.pi / 6  # 相位偏移π/6，使最高温出现在14点
    diurnal_temp = diurnal_midline + diurnal_amplitude * math.sin(diurnal_phase)
    
    # 1.2 四季正弦波：周期365天
    # 高低差10度，中线20度
    seasonal_amplitude = 5.0  # 振幅5度，总差异10度
    seasonal_midline = 20.0
    # 计算四季相位，使夏季出现在6-8月
    seasonal_phase = 2 * math.pi * day_of_year / days_in_year - math.pi / 2  # 相位偏移π/2，使最高温出现在7月
    seasonal_temp = seasonal_midline + seasonal_amplitude * math.sin(seasonal_phase)
    
    # 1.3 标准温度：昼夜+四季
    standard_temp = diurnal_temp + seasonal_temp - seasonal_midline  # 减去一个中线，避免叠加
    
    # 2. 随机项：在标准温度上的随机波动
    # 随机波动范围：±2度
    random_factor = random.uniform(-2.0, 2.0)
    
    # 3. 引力项：拉向标准状态
    # 偏离标准状态越远，引力越大
    # 假设当前温度初始值为标准温度+随机项
    initial_temp = standard_temp + random_factor
    deviation = initial_temp - standard_temp
    # 引力系数：0.1，表示每次调整10%的偏差
    gravity_coefficient = 0.1
    gravity_term = -deviation * gravity_coefficient
    
    # 4. 最终温度
    air_temp = initial_temp + gravity_term
    air_temp = round(air_temp, 1)
    
    # 5. 光照强度：按真实关系换算
    # 计算日出日落时间（简化版）
    # 基于季节调整日出日落时间
    # 夏季日出早，日落晚；冬季日出晚，日落早
    seasonal_factor = math.sin(seasonal_phase)  # 范围[-1, 1]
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
        # 太阳在头顶时（12点）光照最强，日出日落时最弱
        day_minutes = hour + minute / 60
        sun_angle = math.pi * (day_minutes - sunrise) / day_length
        # 真实光照强度范围：0-100 klux
        # 最大值根据季节调整，夏季更强
        max_light = 80 + 20 * seasonal_factor  # 夏季100，冬季60
        light_intensity = max_light * math.sin(sun_angle)
        light_intensity = max(0, min(max_light, light_intensity))
        # 添加小的随机波动（±5%）
        light_intensity *= (1 + random.uniform(-0.05, 0.05))
    else:  # 夜晚
        # 夜晚光照强度：0-1 klux
        light_intensity = random.uniform(0, 1)
    light_intensity = round(light_intensity, 1)
    
    # 6. 二氧化碳浓度：与光照强度相关
    # 光照强时，植物光合作用吸收CO2，浓度降低
    # 光照弱时，植物呼吸作用释放CO2，浓度升高
    base_co2 = 450.0
    # 光照强度归一化到0-1
    normalized_light = min(light_intensity / 100.0, 1.0)
    # CO2浓度范围：380-500 ppm
    co2_variation = 120.0 * (1 - normalized_light)
    co2 = base_co2 + co2_variation
    # 添加小的随机波动（±5%）
    co2 *= (1 + random.uniform(-0.05, 0.05))
    carbon_dioxide = int(round(co2))
    
    # 7. 空气湿度：与温度和光照相关
    # 温度越高，湿度越低；光照越强，蒸发越强，湿度越低
    # 基础湿度：60%
    base_humidity = 60.0
    # 温度影响：每度温度变化影响-0.5%湿度
    temp_effect = -0.5 * (air_temp - 20)
    # 光照影响：每10 klux影响-1%湿度
    light_effect = -0.1 * light_intensity
    # 计算湿度
    air_moisture = base_humidity + temp_effect + light_effect
    # 添加小的随机波动（±3%）
    air_moisture += random.uniform(-3.0, 3.0)
    # 限制范围：40%-85%
    air_moisture = max(40.0, min(85.0, air_moisture))
    air_moisture = round(air_moisture, 1)
    
    # 8. 土壤温度：与空气温度相关，变化缓慢
    # 土壤温度比空气温度变化滞后，波动更小
    soil_temp = air_temp - random.uniform(1.0, 3.0)
    # 添加小的随机波动（±1度）
    soil_temp += random.uniform(-1.0, 1.0)
    soil_temp = round(soil_temp, 1)
    
    # 9. 土壤湿度：变化很小
    # 基础土壤湿度：40%
    base_soil_moisture = 40.0
    # 添加极小的随机波动（±2%）
    soil_moisture = base_soil_moisture + random.uniform(-2.0, 2.0)
    # 限制范围：35%-45%
    soil_moisture = max(35.0, min(45.0, soil_moisture))
    soil_moisture = round(soil_moisture, 1)
    
    return {
        "carbon_dioxide": carbon_dioxide,
        "air_temperature": air_temp,
        "air_moisture": air_moisture,
        "light_intensity": light_intensity,
        "soil_temperature": soil_temp,
        "soil_moisture": soil_moisture
    }


def get_current_time():
    """
    获取当前时间字符串
    
    Returns:
        str: 当前时间，格式：YYYY-MM-DD HH:MM:SS
    """
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


if __name__ == "__main__":
    # 测试传感器读取器
    reader = SensorReader(mode='simulation')
    data = reader.read_sensor_data(greenhouse_id=1)
    print("模拟传感器数据:")
    print(data)
    
    # 测试原有兼容函数
    old_data = random_generate_data()
    print("\n原有函数生成数据:")
    print(old_data)
