#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预测其他参数（土壤温度、二氧化碳浓度、土壤湿度）的数据生成模块
基于文档：大棚环境变量（土壤温湿度、CO₂浓度）预测方案
"""

import numpy as np
from datetime import datetime, timedelta
from sklearn.preprocessing import MinMaxScaler
from scipy.linalg import lstsq


class SoilTempModel:
    """
    土壤温度预测模型：多元线性回归+3步移动平均
    """
    def __init__(self):
        self.beta = None  # 模型参数
        self.scaler = MinMaxScaler()
        self.is_trained = False
    
    def train(self, X, y):
        """
        训练多元线性回归模型
        Args:
            X: 输入特征矩阵 [RH_air(t), RH_air(t-1), L(t)]
            y: 目标值 [T_soil(t)]
        """
        # 添加截距项
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        
        # 最小二乘法求解参数
        beta, _, _, _ = lstsq(X_with_intercept, y)
        self.beta = beta
        self.is_trained = True
    
    def predict(self, X):
        """
        预测土壤温度
        Args:
            X: 输入特征矩阵
        Returns:
            预测值数组
        """
        if not self.is_trained:
            raise ValueError("模型未训练")
        
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        y_pred = np.dot(X_with_intercept, self.beta)
        
        # 直接返回原始预测值，不进行平滑处理
        return y_pred


class SoilMoistureModel:
    """
    土壤湿度预测模型：岭回归+灌溉增益校正
    """
    def __init__(self, lambda_=1.0):
        self.beta = None  # 模型参数
        self.lambda_ = lambda_  # 正则化参数
        self.delta_irri = 15.0  # 灌溉增益，默认15%
        self.scaler = MinMaxScaler()
        self.is_trained = False
    
    def train(self, X, y):
        """
        训练岭回归模型
        Args:
            X: 输入特征矩阵 [RH_air(t), 灌溉标记(t-1), RH_air差值(t)]
            y: 目标值 [RH_soil(t)]
        """
        # 添加截距项
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        
        # 岭回归参数估计
        n_features = X_with_intercept.shape[1]
        I = np.eye(n_features)
        beta = np.linalg.inv(X_with_intercept.T @ X_with_intercept + self.lambda_ * I) @ X_with_intercept.T @ y
        self.beta = beta
        self.is_trained = True
    
    def predict(self, X, irrigation_flags):
        """
        预测土壤湿度
        Args:
            X: 输入特征矩阵
            irrigation_flags: 灌溉标记数组
        Returns:
            预测值数组
        """
        if not self.is_trained:
            raise ValueError("模型未训练")
        
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        y_pred = np.dot(X_with_intercept, self.beta)
        
        # 灌溉增益校正
        for i in range(len(y_pred)):
            if irrigation_flags[i] == 1:
                y_pred[i] += self.delta_irri
        
        return y_pred


class CO2Model:
    """
    CO2浓度预测模型：自回归（AR(p)）+光照强度校正+历史基础水平调整
    """
    def __init__(self, p=2):
        self.phi = None  # AR模型参数
        self.p = p  # AR模型阶数
        self.is_trained = False
        self.historical_mean = None  # 历史CO2平均水平
    
    def train(self, X, y):
        """
        训练自回归模型
        Args:
            X: 输入特征矩阵 [光照强度(t), C(t-1), C(t-2)]
            y: 目标值 [C(t)]
        """
        # 计算历史CO2平均水平
        self.historical_mean = np.mean(y)
        
        # 添加截距项
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        
        # 最小二乘法求解参数
        phi, _, _, _ = lstsq(X_with_intercept, y)
        self.phi = phi
        self.is_trained = True
    
    def predict(self, X, light_intensities, historical_co2_base):
        """
        预测CO2浓度
        Args:
            X: 输入特征矩阵
            light_intensities: 光照强度数组
            historical_co2_base: 历史CO2基础水平（用于调整预测值）
        Returns:
            预测值数组
        """
        if not self.is_trained:
            raise ValueError("模型未训练")
        
        X_with_intercept = np.hstack([np.ones((X.shape[0], 1)), X])
        y_pred = np.dot(X_with_intercept, self.phi)
        
        # 1. 基于光照强度的连续校正
        for i in range(len(y_pred)):
            light = light_intensities[i]
            # 归一化光照强度（0-100范围）
            normalized_light = min(light / 100.0, 1.0)
            
            # 光照强度与CO2浓度呈负相关：光照越强，CO2下降越多
            if light > 10:
                # 光照越强，CO2下降越多（每10分钟）
                co2_change = -2.0 * normalized_light  # 降低变化幅度，使趋势更平滑
            else:
                # 光照越弱，CO2上升越多（每10分钟）
                co2_change = 1.5 * (1 - normalized_light)  # 降低变化幅度
            
            y_pred[i] += co2_change
        
        # 2. 基于历史CO2基础水平的调整
        # 确保预测值与历史基础水平保持一致
        for i in range(len(y_pred)):
            # 计算与历史基础水平的偏差
            deviation = y_pred[i] - historical_co2_base
            # 逐步回归到历史基础水平，避免偏离太远
            # 使用0.1的权重，使调整平滑
            y_pred[i] = y_pred[i] - deviation * 0.1
        
        return y_pred


def get_historical_data(greenhouse_id, db, lookback=24):
    """
    获取历史数据用于训练和预测
    Args:
        greenhouse_id: 温室ID
        db: 数据库会话
        lookback: 回溯天数
    Returns:
        历史数据字典
    """
    from flask_models import SensorData
    
    # 获取最近lookback天的数据
    end_time = datetime.now()
    start_time = end_time - timedelta(days=lookback)
    
    data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == greenhouse_id,
        SensorData.dt >= start_time,
        SensorData.dt <= end_time
    ).order_by(SensorData.dt.asc()).all()
    
    # 转换为数组
    air_temp = []
    air_moisture = []
    light_intensity = []
    carbon_dioxide = []
    soil_temp = []
    soil_moisture = []
    timestamps = []
    
    for item in data:
        air_temp.append(item.air_temperature)
        air_moisture.append(item.air_moisture)
        light_intensity.append(item.light_intensity)
        carbon_dioxide.append(item.carbon_dioxide)
        soil_temp.append(item.soil_temperature)
        soil_moisture.append(item.soil_moisture)
        timestamps.append(item.dt)
    
    return {
        'air_temp': np.array(air_temp),
        'air_moisture': np.array(air_moisture),
        'light_intensity': np.array(light_intensity),
        'carbon_dioxide': np.array(carbon_dioxide),
        'soil_temp': np.array(soil_temp),
        'soil_moisture': np.array(soil_moisture),
        'timestamps': np.array(timestamps)
    }


def extract_features(historical_data, air_temp_future, air_moisture_future, light_future):
    """
    提取特征用于预测
    Args:
        historical_data: 历史数据字典
        air_temp_future: 未来空气温度预测
        air_moisture_future: 未来空气湿度预测
        light_future: 未来光照预测
    Returns:
        特征字典
    """
    # 历史数据
    air_temp = historical_data['air_temp']
    air_moisture = historical_data['air_moisture']
    light_intensity = historical_data['light_intensity']
    carbon_dioxide = historical_data['carbon_dioxide']
    soil_temp = historical_data['soil_temp']
    soil_moisture = historical_data['soil_moisture']
    
    # 合并历史数据和未来预测
    all_air_temp = np.concatenate([air_temp, air_temp_future])
    all_air_moisture = np.concatenate([air_moisture, air_moisture_future])
    all_light = np.concatenate([light_intensity, light_future])
    all_co2 = np.concatenate([carbon_dioxide, [carbon_dioxide[-1]] * len(air_temp_future)])  # 初始化CO2未来值为历史最后一个值
    
    # 生成特征
    features = {
        # 土壤温度特征: [T_air(t), T_air(t-1), L累积(t)]
        'soil_temp': {
            'X': []
        },
        # 土壤湿度特征: [RH_air(t), 灌溉标记(t-1), RH_air差值(t)]
        'soil_moisture': {
            'X': [],
            'irrigation_flags': []
        },
        # CO2特征: [光照强度(t), C(t-1), C(t-2)]
        'co2': {
            'X': [],
            'light_intensities': []
        }
    }
    
    # 生成未来时间点的特征
    for i in range(len(air_temp_future)):
        t = len(air_temp) + i  # 未来时间点索引
        
        # 土壤温度特征
        # T_air(t), T_air(t-1), L累积(t)
        if t >= 1:
            temp_feat = [
                all_air_temp[t],
                all_air_temp[t-1],
                np.sum(all_light[t-1:t+1])  # 1小时内光照累积
            ]
        else:
            # 使用历史最后一个数据点
            temp_feat = [
                all_air_temp[t],
                air_temp[-1],
                np.sum(all_light[t:t+1])
            ]
        features['soil_temp']['X'].append(temp_feat)
        
        # 土壤湿度特征
        # RH_air(t), 灌溉标记(t-1), RH_air差值(t)
        if t >= 1:
            rh_diff = all_air_moisture[t] - all_air_moisture[t-1]
        else:
            rh_diff = all_air_moisture[t] - air_moisture[-1]
        
        # 简化：假设没有灌溉信息，灌溉标记为0
        moisture_feat = [
            all_air_moisture[t],
            0,  # 灌溉标记(t-1)
            rh_diff
        ]
        features['soil_moisture']['X'].append(moisture_feat)
        features['soil_moisture']['irrigation_flags'].append(0)
        
        # CO2特征
        # 光照强度(t), C(t-1), C(t-2)
        # 使用实际光照强度，而非简单的0/1标记
        current_light = all_light[t]  # 当前时间点的实际光照强度
        
        if t >= 2:
            co2_feat = [
                current_light,  # 使用实际光照强度
                all_co2[t-1],  # 使用CO2历史值
                all_co2[t-2]   # 使用CO2历史值
            ]
        elif t >= 1:
            co2_feat = [
                current_light,  # 使用实际光照强度
                all_co2[t-1],  # 使用CO2历史值
                carbon_dioxide[-1]  # 使用CO2历史值
            ]
        else:
            co2_feat = [
                current_light,  # 使用实际光照强度
                carbon_dioxide[-1],  # 使用CO2历史值
                carbon_dioxide[-1] if len(carbon_dioxide) > 1 else carbon_dioxide[0]  # 使用CO2历史值
            ]
        features['co2']['X'].append(co2_feat)
        features['co2']['light_intensities'].append(current_light)
    
    # 转换为numpy数组
    features['soil_temp']['X'] = np.array(features['soil_temp']['X'])
    features['soil_moisture']['X'] = np.array(features['soil_moisture']['X'])
    features['soil_moisture']['irrigation_flags'] = np.array(features['soil_moisture']['irrigation_flags'])
    features['co2']['X'] = np.array(features['co2']['X'])
    features['co2']['light_intensities'] = np.array(features['co2']['light_intensities'])
    
    return features


def predict_other_parameters(greenhouse_id, last_timestamp, target_time, smooth_method=None, smooth_params=None, 
                            air_temp_future=None, air_moisture_future=None, light_future=None):
    """
    预测其他参数（土壤温度、二氧化碳浓度、土壤湿度）的数据
    基于文档：大棚环境变量（土壤温湿度、CO₂浓度）预测方案
    
    Args:
        greenhouse_id: 温室ID
        last_timestamp: 最后一条真实数据的时间戳（字符串格式：YYYY-MM-DD HH:MM:SS）
        target_time: 目标预测时间（字符串格式：YYYY-MM-DD HH:MM）
        smooth_method: 平滑方法（未使用）
        smooth_params: 平滑参数（未使用）
        air_temp_future: GRU模型预测的未来空气温度数据
        air_moisture_future: GRU模型预测的未来空气湿度数据
        light_future: GRU模型预测的未来光照数据
    
    Returns:
        list: 包含预测数据的列表，每个元素是一个字典
    """
    # 导入数据库模型
    from flask_models import db, SensorData
    
    # 将时间字符串转换为datetime对象
    last_dt = datetime.strptime(last_timestamp, '%Y-%m-%d %H:%M:%S')
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M')
    
    # 计算预测步数（每10分钟一个数据点）
    time_diff = target_dt - last_dt
    total_minutes = int(time_diff.total_seconds() / 60)
    steps = max(1, total_minutes // 10)
    
    # 1. 获取历史数据用于训练
    historical_data = get_historical_data(greenhouse_id, db, lookback=7)
    
    # 2. 训练模型
    models = {
        'soil_temp': SoilTempModel(),
        'soil_moisture': SoilMoistureModel(),
        'co2': CO2Model()
    }
    
    # 准备训练数据
    if len(historical_data['air_temp']) > 2:
        # 土壤温度训练数据
        # X: [T_air(t), T_air(t-1), L累积(t)]
        X_soil_temp = []
        y_soil_temp = []
        for i in range(1, len(historical_data['air_temp'])):
            X_soil_temp.append([
                historical_data['air_temp'][i],
                historical_data['air_temp'][i-1],
                np.sum(historical_data['light_intensity'][i-1:i+1])
            ])
            y_soil_temp.append(historical_data['soil_temp'][i])
        
        if X_soil_temp and y_soil_temp:
            models['soil_temp'].train(np.array(X_soil_temp), np.array(y_soil_temp))
        
        # 土壤湿度训练数据
        # X: [RH_air(t), 灌溉标记(t-1), RH_air差值(t)]
        X_soil_moisture = []
        y_soil_moisture = []
        irrigation_flags_train = []
        for i in range(1, len(historical_data['air_moisture'])):
            rh_diff = historical_data['air_moisture'][i] - historical_data['air_moisture'][i-1]
            X_soil_moisture.append([
                historical_data['air_moisture'][i],
                0,  # 简化：没有灌溉信息
                rh_diff
            ])
            y_soil_moisture.append(historical_data['soil_moisture'][i])
            irrigation_flags_train.append(0)
        
        if X_soil_moisture and y_soil_moisture:
            models['soil_moisture'].train(np.array(X_soil_moisture), np.array(y_soil_moisture))
        
        # CO2训练数据
        # X: [光照强度(t), C(t-1), C(t-2)]
        X_co2 = []
        y_co2 = []
        for i in range(2, len(historical_data['carbon_dioxide'])):
            # 使用实际光照强度，而非简单的0/1标记
            light_intensity = historical_data['light_intensity'][i]
            
            X_co2.append([
                light_intensity,  # 使用实际光照强度
                historical_data['carbon_dioxide'][i-1],
                historical_data['carbon_dioxide'][i-2]
            ])
            y_co2.append(historical_data['carbon_dioxide'][i])
        
        if X_co2 and y_co2:
            models['co2'].train(np.array(X_co2), np.array(y_co2))
    
    # 3. 处理GRU模型预测的空气温湿度和光照数据
    # 如果没有提供GRU预测数据，使用简单趋势预测作为替代
    if air_temp_future is None or len(air_temp_future) < steps:
        def simple_trend_predict(historical, steps):
            """简单趋势预测"""
            if len(historical) < 2:
                return [historical[-1]] * steps
            slope = (historical[-1] - historical[0]) / len(historical)
            future = [historical[-1] + slope * (i+1) for i in range(steps)]
            return future
        
        air_temp_future = simple_trend_predict(historical_data['air_temp'], steps)
        air_moisture_future = simple_trend_predict(historical_data['air_moisture'], steps)
        light_future = simple_trend_predict(historical_data['light_intensity'], steps)
    
    # 确保预测数据长度与步数一致
    air_temp_future = air_temp_future[:steps]
    air_moisture_future = air_moisture_future[:steps]
    light_future = light_future[:steps]
    
    # 4. 提取特征
    features = extract_features(historical_data, air_temp_future, air_moisture_future, light_future)
    
    # 5. 预测
    predictions = {
        'soil_temp': [],
        'soil_moisture': [],
        'co2': []
    }
    
    # 土壤温度预测
    if models['soil_temp'].is_trained:
        predictions['soil_temp'] = models['soil_temp'].predict(features['soil_temp']['X']).tolist()
    else:
        # 简化预测：比空气温度低2度
        predictions['soil_temp'] = [temp - 2.0 for temp in air_temp_future]
    
    # 土壤湿度预测
    if models['soil_moisture'].is_trained:
        predictions['soil_moisture'] = models['soil_moisture'].predict(
            features['soil_moisture']['X'],
            features['soil_moisture']['irrigation_flags']
        ).tolist()
    else:
        # 简化预测：固定值
        predictions['soil_moisture'] = [40.0] * steps
    
    # 计算历史CO2基础水平（最近24小时的平均值）
    historical_co2_base = historical_data['carbon_dioxide'][-24:].mean() if len(historical_data['carbon_dioxide']) >= 24 else historical_data['carbon_dioxide'].mean() if len(historical_data['carbon_dioxide']) > 0 else 450.0
    
    # CO2预测
    if models['co2'].is_trained:
        predictions['co2'] = models['co2'].predict(
            features['co2']['X'],
            features['co2']['light_intensities'],
            historical_co2_base  # 传递历史CO2基础水平
        ).tolist()
    else:
        # 简化预测：基于光照强度、历史趋势和基础水平
        predictions['co2'] = []
        # 使用最后一个历史CO2值作为起点，结合历史基础水平
        last_co2 = historical_data['carbon_dioxide'][-1] if len(historical_data['carbon_dioxide']) > 0 else 450.0
        # 加权结合最后值和历史基础水平（70%最后值 + 30%基础水平）
        current_co2 = last_co2 * 0.7 + historical_co2_base * 0.3
        
        # 计算历史趋势（最近10个点）
        historical_trend = 0
        if len(historical_data['carbon_dioxide']) > 10:
            historical_trend = (historical_data['carbon_dioxide'][-1] - historical_data['carbon_dioxide'][-11]) / 10
        
        for i, light in enumerate(light_future):
            # 基于光照强度的连续变化，而非固定值
            normalized_light = min(light / 100.0, 1.0)
            
            # 计算变化率，与光照强度呈负相关
            # 白天（光照>10）：CO2缓慢下降
            # 夜间（光照<=10）：CO2缓慢上升
            if light > 10:
                # 光照越强，下降越明显，但变化率平滑
                change_rate = -2.0 * normalized_light  # 每10分钟变化量，最大-2ppm
            else:
                # 光照越弱，上升越明显
                change_rate = 1.5 * (1 - normalized_light)  # 每10分钟变化量，最大1.5ppm
            
            # 更新当前CO2值，确保变化平滑
            current_co2 = current_co2 + change_rate
            
            # 添加历史趋势考虑：保持趋势的连续性
            current_co2 = current_co2 + historical_trend * 0.3
            
            # 确保预测值围绕历史基础水平波动，避免长时间偏离
            # 计算与历史基础水平的偏差
            deviation = current_co2 - historical_co2_base
            # 逐步回归到历史基础水平，避免长时间保持极端值
            current_co2 = current_co2 - deviation * 0.05
            
            # 限制CO2值在合理范围内
            current_co2 = max(350.0, min(current_co2, 1000.0))
            predictions['co2'].append(current_co2)
    
    # 6. 生成预测结果
    predicted_data = []
    for i in range(steps):
        # 计算当前预测时间点
        current_dt = last_dt + timedelta(minutes=(i+1)*10)
        
        # 构建预测数据字典
        predicted_data.append({
            "dt": current_dt.strftime('%Y-%m-%d %H:%M:%S'),
            "carbon_dioxide": int(round(predictions['co2'][i])),
            "soil_temperature": round(predictions['soil_temp'][i], 1),
            "soil_moisture": round(predictions['soil_moisture'][i], 1)
        })
    
    return predicted_data
