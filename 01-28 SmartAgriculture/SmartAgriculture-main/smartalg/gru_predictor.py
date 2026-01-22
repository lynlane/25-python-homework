import torch
import torch.nn as nn
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime, timedelta
from flask_models import SensorData, db
import random


class GRUPredictor(nn.Module):
    def __init__(self, input_size=3, hidden_size=64, output_size=3, num_layers=2, dropout=0.2):
        super(GRUPredictor, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # GRU layer with batch_first=True
        self.gru = nn.GRU(input_size, hidden_size, num_layers, batch_first=True, dropout=dropout)
        
        # Linear layer for output
        self.fc = nn.Linear(hidden_size, output_size)
        
    def forward(self, x):
        # Initialize hidden state with zeros
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size)
        
        # Forward propagate GRU
        out, _ = self.gru(x, h0)
        
        # Decode the hidden state of the last time step
        out = self.fc(out[:, -1, :])
        
        return out


class SensorDataProcessor:
    def __init__(self, lookback=60, forecast=30):
        self.lookback = lookback  # 60分钟历史数据
        self.forecast = forecast  # 30分钟预测
        self.scaler = MinMaxScaler()
        
    def get_historical_data(self, greenhouse_id):
        """从数据库获取历史传感器数据"""
        # 获取最近lookback+1条数据
        data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id
        ).order_by(SensorData.dt.desc()).limit(self.lookback + 1)
        
        # 转换为列表并按时间升序排序
        data_list = sorted(data, key=lambda x: x.dt)
        
        if len(data_list) < self.lookback + 1:
            return None
        
        # 提取所需特征：空气温度、空气湿度、光照强度
        features = []
        timestamps = []
        
        for item in data_list:
            features.append([
                item.air_temperature,
                item.air_moisture,
                item.light_intensity
            ])
            timestamps.append(item.dt.strftime('%Y-%m-%d %H:%M:%S'))
        
        return np.array(features), timestamps
    
    def preprocess_data(self, data):
        """预处理数据，包括归一化"""
        # 归一化
        scaled_data = self.scaler.fit_transform(data)
        
        return scaled_data
    
    def create_sequences(self, data):
        """创建时序序列"""
        X = []
        
        for i in range(len(data) - self.lookback):
            X.append(data[i:i+self.lookback])
        
        return np.array(X)


class Predictor:
    def __init__(self):
        self.model = GRUPredictor()
        self.processor = SensorDataProcessor()
        self.scaler = MinMaxScaler()
        
        # 尝试加载预训练模型，如果不存在则使用随机权重
        self.model.eval()
        self.load_pretrained_model()
    
    def load_pretrained_model(self):
        """加载预训练模型"""
        import os
        model_path = f'gru_model_greenhouse_1.pth'  # 默认使用大棚1的模型
        
        if os.path.exists(model_path):
            try:
                checkpoint = torch.load(model_path)
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.scaler.set_params(**checkpoint['scaler_state'])
                print(f"成功加载预训练模型: {model_path}")
            except Exception as e:
                print(f"加载模型失败: {e}")
        else:
            print("未找到预训练模型，使用随机权重")
    
    def predict(self, greenhouse_id):
        """预测未来30分钟的传感器数据"""
        # 获取历史数据
        result = self.processor.get_historical_data(greenhouse_id)
        
        if result is None:
            return None
        
        historical_data, timestamps = result
        
        # 预处理数据 - 使用已加载的scaler或拟合新数据
        # 检查scaler是否已拟合（通过检查mean_属性是否存在）
        if not hasattr(self.scaler, 'mean_'):
            # 如果scaler未拟合，则拟合当前数据
            self.scaler.fit(historical_data)
        
        scaled_data = self.scaler.transform(historical_data)
        
        # 创建序列
        sequences = self.processor.create_sequences(scaled_data)
        
        if len(sequences) == 0:
            return None
        
        # 使用最后一个序列作为输入
        last_sequence = sequences[-1]
        
        # 转换为PyTorch张量
        last_sequence = torch.tensor(last_sequence, dtype=torch.float32).unsqueeze(0)
        
        # 递归预测未来30分钟
        predictions = []
        current_input = last_sequence
        
        # 获取最后一个时间戳
        last_time = datetime.strptime(timestamps[-1], '%Y-%m-%d %H:%M:%S')
        
        with torch.no_grad():
            for i in range(self.processor.forecast):
                # 预测下一个时间步
                output = self.model(current_input)
                
                # 反归一化预测结果
                prediction = output.numpy().reshape(1, -1)
                prediction = self.scaler.inverse_transform(prediction)[0]
                
                # 生成预测时间戳
                next_time = last_time + timedelta(minutes=i+1)
                next_time_str = next_time.strftime('%Y-%m-%d %H:%M:%S')
                
                # 保存预测结果，转换为Python原生类型
                predictions.append({
                    'dt': next_time_str,
                    'air_temperature': float(prediction[0]),
                    'air_moisture': float(prediction[1]),
                    'light_intensity': float(prediction[2])
                })
                
                # 更新输入序列，移除最旧的时间步，添加新的预测结果
                scaled_prediction = self.scaler.transform(prediction.reshape(1, -1))
                current_input = torch.cat([
                    current_input[:, 1:, :],
                    torch.tensor(scaled_prediction, dtype=torch.float32).unsqueeze(1)
                ], dim=1)
        
        return predictions


# 创建全局预测器实例
predictor = Predictor()