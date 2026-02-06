import random
from flask_models import *
from sqlalchemy import and_
import numpy as np
from datetime import datetime
# 导入传感器读取模块
from sensor_reader import random_generate_data as sensor_random_generate_data

success_result = {
    "code": 200,
    "message": "success",
    "data": {}
}

notfound_result = {
    "code": 404,
    "message": "查找的实体不存在",
    "data": {}
}

def get_history_sensordata(gid, sd, ed):
    # 按时间正序排序，确保数据从旧到新排列
    try:
        # 转换前端传递的时间字符串为datetime对象
        start_datetime = datetime.strptime(sd, '%Y-%m-%d %H:%M')
        end_datetime = datetime.strptime(ed, '%Y-%m-%d %H:%M')
        
        # 添加调试信息
        # print(f"查询条件：greenhouse_id={gid}, start_datetime={start_datetime}, end_datetime={end_datetime}")
        
        history = db.session.query(SensorData).filter(
            and_(
                SensorData.greenhouse_id == gid,
                SensorData.dt.between(start_datetime, end_datetime)
            )
        ).order_by(SensorData.dt.asc())
        
        l = [x.to_dict() for x in history]
        
        # 添加调试信息
        # print(f"查询结果数量：{len(l)}")
        # if l:
        #     print(f"第一条数据时间：{l[0]['dt']}")
        #     print(f"最后一条数据时间：{l[-1]['dt']}")
        
        return l
    except Exception as e:
        # print(f"查询历史数据失败：{str(e)}")
        return []


def median_filter(data, window_size=5):
    """中位滤波算法，能有效抑制噪声，使平滑曲线处于数据中间"""
    if len(data) < window_size:
        return data
    
    smoothed = np.zeros_like(data)
    for i in range(len(data)):
        # 使用对称窗口，确保平滑数据与原始数据时间对齐
        half_window = window_size // 2
        start = max(0, i - half_window)
        end = min(len(data), i + half_window + 1)
        window = data[start:end]
        # 对窗口内的数据进行排序，取中间值
        smoothed[i] = np.median(window)
    return smoothed


def moving_average_filter(data, window_size=5):
    """移动平均滤波算法，计算窗口内数据的平均值"""
    if len(data) < window_size:
        return data
    
    smoothed = np.zeros_like(data)
    for i in range(len(data)):
        # 使用对称窗口，确保平滑数据与原始数据时间对齐
        half_window = window_size // 2
        start = max(0, i - half_window)
        end = min(len(data), i + half_window + 1)
        window = data[start:end]
        # 计算窗口内数据的平均值
        smoothed[i] = np.mean(window)
    return smoothed


def exponential_smoothing(data, alpha=0.3):
    """指数平滑算法，对历史数据进行加权平均，近期数据权重更大"""
    if len(data) < 2:
        return data
    
    smoothed = np.zeros_like(data)
    smoothed[0] = data[0]
    for i in range(1, len(data)):
        # 平滑值 = 平滑系数 * 当前值 + (1 - 平滑系数) * 前一个平滑值
        smoothed[i] = alpha * data[i] + (1 - alpha) * smoothed[i-1]
    return smoothed


def gaussian_filter(data, window_size=5, sigma=1.0):
    """高斯滤波算法，使用高斯权重对窗口内数据进行加权平均"""
    if len(data) < window_size:
        return data
    
    smoothed = np.zeros_like(data)
    for i in range(len(data)):
        start = max(0, i - window_size // 2)
        end = min(len(data), i + window_size // 2 + 1)
        window_data = data[start:end]
        
        # 为当前窗口生成匹配长度的高斯权重
        current_window_size = len(window_data)
        window = np.arange(current_window_size)
        gaussian_weights = np.exp(-0.5 * ((window - current_window_size // 2) / sigma) ** 2)
        gaussian_weights /= np.sum(gaussian_weights)  # 归一化
        
        # 应用高斯权重
        smoothed[i] = np.sum(window_data * gaussian_weights)
    return smoothed


def low_pass_filter(data, cutoff=0.3):
    """一阶低通滤波算法，去除高频噪声"""
    if len(data) < 2:
        return data
    
    smoothed = np.zeros_like(data)
    smoothed[0] = data[0]
    for i in range(1, len(data)):
        # 平滑值 = cutoff * 当前值 + (1 - cutoff) * 前一个平滑值
        smoothed[i] = cutoff * data[i] + (1 - cutoff) * smoothed[i-1]
    return smoothed


def kalman_filter(data, q=0.1, r=0.1):
    """卡尔曼滤波算法，适用于线性系统的状态估计
    
    Args:
        data: 原始数据列表
        q: 过程噪声协方差
        r: 测量噪声协方差
    
    Returns:
        平滑后的数据列表
    """
    if len(data) < 2:
        return data
    
    smoothed = np.zeros_like(data)
    smoothed[0] = data[0]
    p = 1.0  # 初始估计误差协方差
    
    for i in range(1, len(data)):
        # 预测步骤
        x_pred = smoothed[i-1]
        p_pred = p + q
        
        # 更新步骤
        k = p_pred / (p_pred + r)  # 卡尔曼增益
        x_update = x_pred + k * (data[i] - x_pred)
        p = (1 - k) * p_pred
        
        smoothed[i] = x_update
    return smoothed


def bilateral_filter(data, window_size=5, sigma_d=1.0, sigma_r=1.0):
    """双边滤波算法，同时考虑空间距离和像素值差异
    
    Args:
        data: 原始数据列表
        window_size: 窗口大小
        sigma_d: 空间高斯函数标准差
        sigma_r: 值域高斯函数标准差
    
    Returns:
        平滑后的数据列表
    """
    if len(data) < window_size:
        return data
    
    smoothed = np.zeros_like(data)
    for i in range(len(data)):
        start = max(0, i - window_size // 2)
        end = min(len(data), i + window_size // 2 + 1)
        
        filtered_value = 0.0
        total_weight = 0.0
        
        for j in range(start, end):
            # 计算空间距离权重
            spatial_dist = abs(i - j)
            w_d = np.exp(-0.5 * (spatial_dist ** 2) / (sigma_d ** 2))
            
            # 计算值域权重
            range_dist = abs(data[i] - data[j])
            w_r = np.exp(-0.5 * (range_dist ** 2) / (sigma_r ** 2))
            
            # 总权重
            weight = w_d * w_r
            filtered_value += data[j] * weight
            total_weight += weight
        
        if total_weight > 0:
            smoothed[i] = filtered_value / total_weight
        else:
            smoothed[i] = data[i]
    return smoothed


def wavelet_denoising(data, wavelet='db4', level=1):
    """小波变换去噪，使用小波系数阈值处理
    
    Args:
        data: 原始数据列表
        wavelet: 小波基函数
        level: 分解层数
    
    Returns:
        平滑后的数据列表
    """
    if len(data) < 2:
        return data
    
    # 确保数据长度是偶数
    data_even = data.copy()
    if len(data_even) % 2 != 0:
        data_even = data_even[:-1]
    
    # 使用PyWavelets库进行小波变换
    try:
        import pywt
        # 小波分解
        coeffs = pywt.wavedec(data_even, wavelet, level=level)
        
        # 计算阈值
        sigma = np.median(np.abs(coeffs[-1])) / 0.6745
        threshold = sigma * np.sqrt(2 * np.log(len(data_even)))
        
        # 应用软阈值
        coeffs[1:] = [pywt.threshold(c, threshold, mode='soft') for c in coeffs[1:]]
        
        # 小波重构
        smoothed = pywt.waverec(coeffs, wavelet)
        
        # 如果原始数据是奇数长度，补回最后一个值
        if len(data) % 2 != 0:
            smoothed = np.append(smoothed, data[-1])
        
        return smoothed
    except ImportError:
        # 如果没有PyWavelets库，返回原始数据
        return data
    except Exception as e:
        # 处理其他可能的异常
        return data


def weighted_moving_average_filter(data, weights=None, window_size=5):
    """移动加权平均滤波（WMA），对滑动窗口内的数据赋予不同权重
    
    Args:
        data: 原始数据列表
        weights: 权重列表，长度应等于window_size
        window_size: 窗口大小
    
    Returns:
        平滑后的数据列表
    """
    if len(data) < window_size:
        return data
    
    # 如果未提供权重，使用线性递增权重
    if weights is None:
        weights = np.linspace(1, window_size, window_size)
    elif len(weights) != window_size:
        # 如果权重长度与窗口大小不匹配，重新生成
        weights = np.linspace(1, window_size, window_size)
    
    # 归一化权重
    weights = weights / np.sum(weights)
    
    smoothed = np.zeros_like(data)
    for i in range(len(data)):
        # 使用对称窗口，确保平滑数据与原始数据时间对齐
        half_window = window_size // 2
        start = max(0, i - half_window)
        end = min(len(data), i + half_window + 1)
        window = data[start:end]
        
        # 重新生成与当前窗口长度匹配的权重
        adjusted_weights = np.linspace(1, len(window), len(window))
        adjusted_weights = adjusted_weights / np.sum(adjusted_weights)
        
        # 应用加权平均
        smoothed[i] = np.sum(window * adjusted_weights)
    return smoothed


def smooth_data(data, method='median', params=None):
    """统一的平滑数据接口，支持多种平滑算法
    
    Args:
        data: 原始数据列表
        method: 平滑算法名称，可选值：
                'median'（中位滤波）、
                'moving_average'（移动平均）、
                'exponential'（指数平滑）、
                'gaussian'（高斯滤波）、
                'low_pass'（低通滤波）、
                'kalman'（卡尔曼滤波）、
                'bilateral'（双边滤波）、
                'wavelet'（小波去噪）、
                'weighted_moving_average'（加权移动平均）
        params: 算法参数，字典类型
    
    Returns:
        平滑后的数据列表
    """
    if params is None:
        params = {}
    
    data_np = np.array(data)  # 转换为numpy数组以提高处理效率
    
    # 初始化结果变量
    smoothed_result = None
    
    if method == 'median':
        window_size = params.get('window_size', 15)
        smoothed_result = median_filter(data_np, window_size)
    elif method == 'moving_average':
        window_size = params.get('window_size', 8)
        smoothed_result = moving_average_filter(data_np, window_size)
    elif method == 'exponential':
        alpha = params.get('alpha', 0.3)
        smoothed_result = exponential_smoothing(data_np, alpha)
    elif method == 'gaussian':
        window_size = params.get('window_size', 9)
        sigma = params.get('sigma', 500)
        smoothed_result = gaussian_filter(data_np, window_size, sigma)
    elif method == 'low_pass':
        cutoff = params.get('cutoff', 0.3)
        smoothed_result = low_pass_filter(data_np, cutoff)
    elif method == 'kalman':
        q = params.get('q', 0.1)
        r = params.get('r', 0.97)
        smoothed_result = kalman_filter(data_np, q, r)
    elif method == 'bilateral':
        window_size = params.get('window_size', 10)
        sigma_d = params.get('sigma_d', 50)
        sigma_r = params.get('sigma_r', 50)
        smoothed_result = bilateral_filter(data_np, window_size, sigma_d, sigma_r)
    elif method == 'wavelet':
        wavelet = params.get('wavelet', 'db4')
        level = params.get('level', 5)
        smoothed_result = wavelet_denoising(data_np, wavelet, level)
    elif method == 'weighted_moving_average':
        window_size = params.get('window_size', calculate_optimal_window_size(len(data)))
        weights = params.get('weights', None)
        smoothed_result = weighted_moving_average_filter(data_np, weights, window_size)
    else:
        # 默认使用中位滤波
        window_size = params.get('window_size', calculate_optimal_window_size(len(data)))
        smoothed_result = median_filter(data_np, window_size)
    
    # 确保返回列表类型
    if isinstance(smoothed_result, np.ndarray):
        return smoothed_result.tolist()
    elif isinstance(smoothed_result, list):
        return smoothed_result
    else:
        return data

def calculate_optimal_window_size(data_length):
    """根据数据长度计算最优的滤波窗口大小，数据越长，窗口越大"""
    if data_length < 10:
        return 3
    elif data_length < 50:
        return 5
    elif data_length < 100:
        return 7
    elif data_length < 200:
        return 9
    else:
        return 11

def random_generate_data(dt=None):
    """
    生成随机传感器数据
    调用传感器读取模块的函数
    
    Args:
        dt: 数据对应的时间（datetime对象），如果为None则使用当前时间
    """
    # 调用传感器读取模块的随机数据生成函数
    data = sensor_random_generate_data(dt=dt)
    
    # print(data['carbon_dioxide'], data['air_temperature'], data['air_moisture'],
    #       data['light_intensity'], data['soil_temperature'], data['soil_moisture'])
    
    return data


def convert_orm_to_showing_sensor_data(sensor_data_list, real_data_end_time=None, smooth_method='median', smooth_params=None, greenhouse_id=None):
    # print(f"\n=== 开始转换数据 ===")
    # print(f"原始数据数量: {len(sensor_data_list)}")
    # print(f"真实数据截止时间: {real_data_end_time}")
    # print(f"平滑算法: {smooth_method}")
    # print(f"平滑参数: {smooth_params}")
    
    return_msg = {
        "chat1": {
            "columns": ['日期', '空气温度', '平滑温度'],
            "rows": [
            ]
        },

        "chat2": {
            "columns": ['日期', '空气湿度', '平滑湿度'],
            "rows": [
            ]
        },

        "chat3": {
            "columns": ['日期', '二氧化碳浓度', '平滑二氧化碳'],
            "rows": [
            ]
        },

        "chat4": {
            "columns": ['日期', '光照度', '平滑光照度'],
            "rows": [
            ]
        },

        "chat5": {
            "columns": ['日期', '土壤温度', '平滑土壤温度'],
            "rows": [
            ]
        },

        "chat6": {
            "columns": ['日期', '土壤湿度', '平滑土壤湿度'],
            "rows": [
            ]
        }
    }

    # 初始化行数据列表
    chat1_rows = []  # 空气温度
    chat2_rows = []  # 空气湿度
    chat3_rows = []  # 二氧化碳浓度
    chat4_rows = []  # 光照度
    chat5_rows = []  # 土壤温度
    chat6_rows = []  # 土壤湿度
    
    # 提取所有数据
    dates = []
    air_temperatures = []
    air_moistures = []
    carbon_dioxides = []
    light_intensities = []
    soil_temperatures = []
    soil_moistures = []

    for i, sensor_data in enumerate(sensor_data_list):
        dt = sensor_data["dt"]
        dates.append(dt)
        air_temperatures.append(sensor_data['air_temperature'])
        air_moistures.append(sensor_data['air_moisture'])
        carbon_dioxides.append(sensor_data['carbon_dioxide'])
        light_intensities.append(sensor_data['light_intensity'])
        soil_temperatures.append(sensor_data['soil_temperature'])
        soil_moistures.append(sensor_data['soil_moisture'])
        
        # 打印前5条原始数据用于调试
        # if i < 5:
        #     print(f"原始数据{i+1}: {sensor_data}")
    
    # 找到真实数据和预测数据的分界点
    real_data_end_index = len(dates)
    if real_data_end_time:
        from datetime import datetime
        real_end_dt = real_data_end_time
        for i, dt_str in enumerate(dates):
            dt = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
            if dt > real_end_dt:
                real_data_end_index = i
                break
    
    # print(f"真实数据行数: {real_data_end_index}, 预测数据行数: {len(dates) - real_data_end_index}")
    
    # 仅对真实数据应用中位滤波算法
    smoothed_air_temperatures = []
    smoothed_air_moistures = []
    smoothed_carbon_dioxides = []
    smoothed_light_intensities = []
    smoothed_soil_temperatures = []
    smoothed_soil_moistures = []
    
    if real_data_end_index > 0:
        # 提取真实数据部分
        real_air_temps = air_temperatures[:real_data_end_index]
        real_air_moists = air_moistures[:real_data_end_index]
        real_carbon_diox = carbon_dioxides[:real_data_end_index]
        real_light_intens = light_intensities[:real_data_end_index]
        real_soil_temps = soil_temperatures[:real_data_end_index]
        real_soil_moists = soil_moistures[:real_data_end_index]
        
        # 计算最优窗口大小
        real_data_length = len(real_air_temps)
        window_size = calculate_optimal_window_size(real_data_length)
        
        # 设置默认平滑参数
        if smooth_params is None:
            smooth_params = {}
        smooth_params.setdefault('window_size', window_size)
        
        # print(f"[DEBUG] 转换数据 - 应用{smooth_method}平滑算法，真实数据长度: {real_data_length}, 平滑参数: {smooth_params}")
        
        # 应用平滑处理
        smoothed_air_temps = smooth_data(real_air_temps, smooth_method, smooth_params)
        smoothed_air_moists = smooth_data(real_air_moists, smooth_method, smooth_params)
        smoothed_carbon_diox = smooth_data(real_carbon_diox, smooth_method, smooth_params)
        smoothed_light_intens = smooth_data(real_light_intens, smooth_method, smooth_params)
        smoothed_soil_temps = smooth_data(real_soil_temps, smooth_method, smooth_params)
        smoothed_soil_moists = smooth_data(real_soil_moists, smooth_method, smooth_params)
        
        # 合并平滑后的真实数据和未平滑的预测数据
        smoothed_air_temperatures = smoothed_air_temps + air_temperatures[real_data_end_index:]
        smoothed_air_moistures = smoothed_air_moists + air_moistures[real_data_end_index:]
        smoothed_carbon_dioxides = smoothed_carbon_diox + carbon_dioxides[real_data_end_index:]
        smoothed_light_intensities = smoothed_light_intens + light_intensities[real_data_end_index:]
        smoothed_soil_temperatures = smoothed_soil_temps + soil_temperatures[real_data_end_index:]
        smoothed_soil_moistures = smoothed_soil_moists + soil_moistures[real_data_end_index:]
    else:
        # 如果没有真实数据，直接使用原始数据
        smoothed_air_temperatures = air_temperatures
        smoothed_air_moistures = air_moistures
        smoothed_carbon_dioxides = carbon_dioxides
        smoothed_light_intensities = light_intensities
        smoothed_soil_temperatures = soil_temperatures
        smoothed_soil_moistures = soil_moistures
    
    # print(f"原始温度数据长度: {len(air_temperatures)}, 处理后平滑温度长度: {len(smoothed_air_temperatures)}")
    # if len(air_temperatures) > 0:
    #     print(f"前5个原始温度: {air_temperatures[:5]}")
    #     print(f"前5个处理后温度: {smoothed_air_temperatures[:5]}")

    # 检查大棚内的传感器状态
    enabled_sensor_types = []
    if greenhouse_id:
        from flask_models import Sensor
        # 获取大棚内所有开启的传感器
        enabled_sensors = db.session.query(Sensor).filter(
            Sensor.greenhouse_id == greenhouse_id,
            Sensor.status == 1
        ).all()
        
        # 提取开启的传感器类型
        for sensor in enabled_sensors:
            sensor_type = sensor.sensor_type
            if sensor_type == "空气温度传感器":
                enabled_sensor_types.append("air_temperature")
            elif sensor_type == "空气湿度传感器":
                enabled_sensor_types.append("air_moisture")
            elif sensor_type == "二氧化碳浓度传感器":
                enabled_sensor_types.append("carbon_dioxide")
            elif sensor_type == "光照传感器":
                enabled_sensor_types.append("light_intensity")
            elif sensor_type == "土壤温度传感器":
                enabled_sensor_types.append("soil_temperature")
            elif sensor_type == "土壤湿度传感器":
                enabled_sensor_types.append("soil_moisture")
        
        # print(f"开启的传感器类型: {enabled_sensor_types}")

    # 构建返回数据
    for i in range(len(dates)):
        dt = dates[i]
        
        # 判断当前数据是真实数据还是预测数据
        is_real_data = i < real_data_end_index
        
        # 空气温度 - 只有当传感器开启时才返回
        if "air_temperature" in enabled_sensor_types or not enabled_sensor_types:
            chat1_rows.append({
                "日期": dt, 
                "空气温度": air_temperatures[i] if is_real_data else None,  # 真实数据显示，预测数据不显示
                "平滑温度": float(smoothed_air_temperatures[i])  # 真实数据部分平滑，预测数据部分直接使用原始预测值
            })

        # 空气湿度 - 只有当传感器开启时才返回
        if "air_moisture" in enabled_sensor_types or not enabled_sensor_types:
            chat2_rows.append({
                "日期": dt, 
                "空气湿度": air_moistures[i] if is_real_data else None,
                "平滑湿度": float(smoothed_air_moistures[i])
            })

        # 二氧化碳浓度 - 只有当传感器开启时才返回
        if "carbon_dioxide" in enabled_sensor_types or not enabled_sensor_types:
            chat3_rows.append({
                "日期": dt, 
                "二氧化碳浓度": carbon_dioxides[i] if is_real_data else None,
                "平滑二氧化碳": float(smoothed_carbon_dioxides[i])
            })

        # 光照度 - 只有当传感器开启时才返回
        if "light_intensity" in enabled_sensor_types or not enabled_sensor_types:
            chat4_rows.append({
                "日期": dt, 
                "光照度": light_intensities[i] if is_real_data else None,
                "平滑光照度": float(smoothed_light_intensities[i])
            })

        # 土壤温度 - 只有当传感器开启时才返回
        if "soil_temperature" in enabled_sensor_types or not enabled_sensor_types:
            chat5_rows.append({
                "日期": dt, 
                "土壤温度": soil_temperatures[i] if is_real_data else None,
                "平滑土壤温度": float(smoothed_soil_temperatures[i])
            })

        # 土壤湿度 - 只有当传感器开启时才返回
        if "soil_moisture" in enabled_sensor_types or not enabled_sensor_types:
            chat6_rows.append({
                "日期": dt, 
                "土壤湿度": soil_moistures[i] if is_real_data else None,
                "平滑土壤湿度": float(smoothed_soil_moistures[i])
            })

    # 添加日志，检查返回数据结构
    # print("\n=== 转换后的数据结构 ===")
    # print(f"chat1 columns: {return_msg['chat1']['columns']}")
    # if chat1_rows and len(chat1_rows) > 0:
    #     print(f"chat1 数据行数: {len(chat1_rows)}")
    #     print(f"chat1 第一行数据: {chat1_rows[0]}")
    #     print(f"chat1 最后一行数据: {chat1_rows[-1]}")
    #     print(f"是否包含空气温度: {'空气温度' in chat1_rows[0]}")
    #     print(f"是否包含平滑温度: {'平滑温度' in chat1_rows[0]}")
    #     print(f"温度值类型: {type(chat1_rows[0]['空气温度']) if chat1_rows[0]['空气温度'] is not None else 'None'}, 平滑温度值类型: {type(chat1_rows[0]['平滑温度'])}")
    
    return_msg['chat1']['rows'] = chat1_rows
    return_msg['chat2']['rows'] = chat2_rows
    return_msg['chat3']['rows'] = chat3_rows
    return_msg['chat4']['rows'] = chat4_rows
    return_msg['chat5']['rows'] = chat5_rows
    return_msg['chat6']['rows'] = chat6_rows
    
    # print("=== 数据转换完成 ===\n")
    return return_msg


# random_generate_data()
