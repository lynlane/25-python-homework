from flask import Flask, render_template, jsonify
import pandas as pd
import os
import numpy as np

app = Flask(__name__)
DATA_FILE = 'data/sensor_data.csv'

def read_data():
    """读取CSV数据"""
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame()
    df = pd.read_csv(DATA_FILE)
    return df

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    """获取所有时序数据"""
    df = read_data()
    if df.empty:
        return jsonify({"error": "No data found"}), 404
    
    # 转换数据格式供前端使用
    data = {
        'timestamp': df['timestamp'].tolist(),
        'air_temp': df['air_temp'].tolist(),
        'air_humidity': df['air_humidity'].tolist(),
        'soil_temp': df['soil_temp'].tolist(),
        'soil_humidity': df['soil_humidity'].tolist()
    }
    return jsonify(data)

@app.route('/api/stats')
def get_stats():
    """计算统计数据"""
    df = read_data()
    if df.empty:
        return jsonify({})
    
    stats = {}
    cols = ['air_temp', 'air_humidity', 'soil_temp', 'soil_humidity']
    
    for col in cols:
        stats[col] = {
            'max': float(df[col].max()),
            'min': float(df[col].min()),
            'avg': round(float(df[col].mean()), 1),
            'current': float(df[col].iloc[-1]) # 最新值
        }
    return jsonify(stats)

# --- 扩展功能：简单的未来预测 (线性趋势) ---
@app.route('/api/predict')
def get_prediction():
    """简单的未来24小时预测模拟"""
    # 实际项目中应使用ARIMA或LSTM模型，这里仅做演示返回模拟数据
    df = read_data()
    last_val = df['air_temp'].iloc[-1]
    
    # 模拟未来24小时 (每小时一个点)
    future_temps = [last_val + np.sin(i) for i in range(24)]
    future_times = pd.date_range(start=pd.to_datetime(df['timestamp'].iloc[-1]), periods=24, freq='H')
    
    return jsonify({
        'times': [t.strftime('%Y-%m-%d %H:%M') for t in future_times],
        'values': future_temps
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)