import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_simulation_data():
    # 设置时间范围：过去24小时，每10分钟一个点
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=24)
    time_index = pd.date_range(start=start_time, end=end_time, freq='10T')
    n = len(time_index)

    # 模拟空气温度：白天高晚上低，范围 15-30度
    # 使用正弦函数模拟昼夜变化 + 随机噪声
    hour_factor = (time_index.hour + time_index.minute / 60)
    air_temp = 22 + 8 * np.sin((hour_factor - 8) * np.pi / 12) + np.random.normal(0, 0.5, n)

    # 模拟空气湿度：通常与温度成反比，范围 40-80%
    air_humidity = 60 - 20 * np.sin((hour_factor - 8) * np.pi / 12) + np.random.normal(0, 2, n)
    # 限制范围
    air_humidity = np.clip(air_humidity, 30, 95)

    # 模拟土壤温度：变化较缓，范围 18-24度
    soil_temp = 21 + 3 * np.sin((hour_factor - 10) * np.pi / 12) + np.random.normal(0, 0.2, n)

    # 模拟土壤湿度：相对稳定，随蒸发缓慢下降，范围 40-60%
    soil_humidity = 50 + np.random.normal(0, 1, n)

    # 创建DataFrame
    df = pd.DataFrame({
        'timestamp': time_index,
        'air_temp': np.round(air_temp, 1),
        'air_humidity': np.round(air_humidity, 1),
        'soil_temp': np.round(soil_temp, 1),
        'soil_humidity': np.round(soil_humidity, 1)
    })

    # 确保目录存在
    if not os.path.exists('data'):
        os.makedirs('data')

    # 保存CSV
    file_path = 'data/sensor_data.csv'
    df.to_csv(file_path, index=False)
    print(f"数据已生成并保存至: {file_path}, 共 {n} 条记录")

if __name__ == "__main__":
    generate_simulation_data()