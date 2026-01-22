import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime, timedelta
from flask_models import SensorData, db
from gru_predictor import GRUPredictor, SensorDataProcessor


class GRUTrainer:
    def __init__(self, greenhouse_id, lookback=60, forecast=30):
        self.greenhouse_id = greenhouse_id
        self.lookback = lookback
        self.forecast = forecast
        self.processor = SensorDataProcessor(lookback, forecast)
        self.model = GRUPredictor()
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.scaler = MinMaxScaler()
    
    def get_training_data(self):
        """获取用于训练的历史数据"""
        # 获取最近30天的传感器数据
        thirty_days_ago = datetime.now() - timedelta(days=30)
        data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == self.greenhouse_id,
            SensorData.dt >= thirty_days_ago
        ).order_by(SensorData.dt.asc()).all()
        
        if len(data) < self.lookback + self.forecast:
            return None, None
        
        # 提取特征
        features = []
        for item in data:
            features.append([
                item.air_temperature,
                item.air_moisture,
                item.light_intensity
            ])
        
        features = np.array(features)
        
        # 归一化
        scaled_features = self.scaler.fit_transform(features)
        
        # 创建训练序列
        X = []
        y = []
        
        for i in range(len(scaled_features) - self.lookback - self.forecast + 1):
            X.append(scaled_features[i:i+self.lookback])
            y.append(scaled_features[i+self.lookback:i+self.lookback+self.forecast, :])
        
        return np.array(X), np.array(y)
    
    def train(self, epochs=100, batch_size=32):
        """训练GRU模型"""
        X, y = self.get_training_data()
        
        if X is None or y is None:
            print(f"温室 {self.greenhouse_id} 历史数据不足，无法训练")
            return False
        
        # 转换为PyTorch张量
        X_tensor = torch.tensor(X, dtype=torch.float32)
        y_tensor = torch.tensor(y, dtype=torch.float32)
        
        # 训练模型
        self.model.train()
        for epoch in range(epochs):
            for i in range(0, len(X_tensor), batch_size):
                batch_X = X_tensor[i:i+batch_size]
                batch_y = y_tensor[i:i+batch_size]
                
                # 前向传播
                outputs = self.model(batch_X)
                loss = self.criterion(outputs, batch_y[:, -1, :])
                
                # 反向传播和优化
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
            
            if (epoch+1) % 10 == 0:
                print(f'Epoch [{epoch+1}/{epochs}], Loss: {loss.item():.4f}')
        
        print("模型训练完成！")
        return True
    
    def save_model(self, path):
        """保存训练好的模型"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'scaler_state': self.scaler.get_params()
        }, path)
    
    def load_model(self, path):
        """加载训练好的模型"""
        checkpoint = torch.load(path)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.scaler.set_params(**checkpoint['scaler_state'])
    
    def predict_with_pretrained(self, historical_data):
        """使用预训练模型进行预测"""
        self.model.eval()
        
        # 归一化历史数据
        scaled_data = self.scaler.transform(historical_data)
        
        # 转换为张量
        input_tensor = torch.tensor(scaled_data[-self.lookback:], dtype=torch.float32).unsqueeze(0)
        
        with torch.no_grad():
            output = self.model(input_tensor)
            
        # 反归一化预测结果
        prediction = output.numpy().reshape(1, -1)
        prediction = self.scaler.inverse_transform(prediction)[0]
        
        return prediction


# 示例用法
if __name__ == "__main__":
    # 创建训练器实例
    trainer = GRUTrainer(greenhouse_id=1)
    
    # 训练模型
    if trainer.train(epochs=50):
        # 保存训练好的模型
        trainer.save_model(f'gru_model_greenhouse_{trainer.greenhouse_id}.pth')
        print("模型已保存！")
    else:
        print("模型训练失败！")
