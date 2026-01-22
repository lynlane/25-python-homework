import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime, timedelta
from flask_models import SensorData, db


class ImprovedGRUPredictor(nn.Module):
    def __init__(self, input_size=3, hidden_size=128, output_size=3, num_layers=2, dropout=0.3):
        super(ImprovedGRUPredictor, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # GRU layer with batch_first=True
        self.gru = nn.GRU(
            input_size,
            hidden_size,
            num_layers,
            batch_first=True,
            dropout=dropout,
            bidirectional=False
        )
        
        # 添加更多全连接层，增加模型容量
        self.fc1 = nn.Linear(hidden_size, 64)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(64, output_size)
        
    def forward(self, x):
        # Initialize hidden state with zeros
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size)
        
        # Forward propagate GRU
        out, _ = self.gru(x, h0)
        
        # 使用最后一个时间步的输出
        out = out[:, -1, :]
        
        # 经过全连接层
        out = self.fc1(out)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        
        return out


class ImprovedSensorDataProcessor:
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
    
    def get_training_data(self, greenhouse_id):
        """获取用于训练的历史数据"""
        # 获取最近30天的传感器数据
        thirty_days_ago = datetime.now() - timedelta(days=30)
        data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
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
        
        # 创建训练序列
        X = []
        y = []
        
        # 为每个时间步创建样本
        for i in range(len(features) - self.lookback - self.forecast + 1):
            # 输入：lookback长度的序列
            X.append(features[i:i+self.lookback])
            # 输出：未来forecast长度的序列
            y.append(features[i+self.lookback:i+self.lookback+self.forecast, :])
        
        return np.array(X), np.array(y)
    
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


class ImprovedGRUTrainer:
    def __init__(self, greenhouse_id, lookback=60, forecast=30):
        self.greenhouse_id = greenhouse_id
        self.lookback = lookback
        self.forecast = forecast
        self.processor = ImprovedSensorDataProcessor(lookback, forecast)
        self.model = ImprovedGRUPredictor()
        
        # 使用AdamW优化器，带有权重衰减
        self.optimizer = optim.AdamW(self.model.parameters(), lr=0.0001, weight_decay=1e-5)
        
        # 使用Huber损失，对异常值更鲁棒
        self.criterion = nn.HuberLoss(delta=0.5)
        
        self.scaler = MinMaxScaler()
    
    def train(self, epochs=200, batch_size=16):
        """训练GRU模型"""
        # 获取训练数据
        X, y = self.processor.get_training_data(self.greenhouse_id)
        
        if X is None or y is None:
            print(f"温室 {self.greenhouse_id} 历史数据不足，无法训练")
            return False
        
        print(f"训练数据形状: X={X.shape}, y={y.shape}")
        
        # 归一化数据
        # 先将数据展平，再归一化
        n_samples, seq_len, n_features = X.shape
        X_reshaped = X.reshape(-1, n_features)
        y_reshaped = y.reshape(-1, n_features)
        
        # 合并数据进行归一化，确保使用相同的缩放参数
        all_data = np.vstack((X_reshaped, y_reshaped))
        self.scaler.fit(all_data)
        
        # 对X和y分别归一化
        X_scaled = self.scaler.transform(X_reshaped).reshape(n_samples, seq_len, n_features)
        y_scaled = self.scaler.transform(y_reshaped).reshape(n_samples, self.forecast, n_features)
        
        # 转换为PyTorch张量
        X_tensor = torch.tensor(X_scaled, dtype=torch.float32)
        y_tensor = torch.tensor(y_scaled, dtype=torch.float32)
        
        # 创建数据加载器
        from torch.utils.data import TensorDataset, DataLoader
        dataset = TensorDataset(X_tensor, y_tensor)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        # 学习率调度器
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer,
            mode='min',
            factor=0.5,
            patience=10,
            min_lr=1e-6
        )
        
        # 训练模型
        self.model.train()
        for epoch in range(epochs):
            epoch_loss = 0.0
            
            for batch_X, batch_y in dataloader:
                # 前向传播
                outputs = self.model(batch_X)
                
                # 计算损失（使用最后一个时间步的预测）
                loss = self.criterion(outputs, batch_y[:, -1, :])
                
                # 反向传播和优化
                self.optimizer.zero_grad()
                loss.backward()
                
                # 梯度裁剪，防止梯度爆炸
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                self.optimizer.step()
                
                epoch_loss += loss.item() * batch_X.size(0)
            
            # 计算平均损失
            avg_loss = epoch_loss / len(dataset)
            
            # 更新学习率
            scheduler.step(avg_loss)
            
            if (epoch+1) % 10 == 0:
                print(f'Epoch [{epoch+1}/{epochs}], Loss: {avg_loss:.6f}, LR: {self.optimizer.param_groups[0]["lr"]:.6f}')
        
        print("模型训练完成！")
        return True
    
    def save_model(self, path):
        """保存训练好的模型"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            # 保存scaler的实际拟合参数，而不仅仅是配置
            'scaler_mean_': self.scaler.mean_ if hasattr(self.scaler, 'mean_') else None,
            'scaler_scale_': self.scaler.scale_ if hasattr(self.scaler, 'scale_') else None,
            'scaler_data_min_': self.scaler.data_min_ if hasattr(self.scaler, 'data_min_') else None,
            'scaler_data_max_': self.scaler.data_max_ if hasattr(self.scaler, 'data_max_') else None,
            'scaler_data_range_': self.scaler.data_range_ if hasattr(self.scaler, 'data_range_') else None,
            'lookback': self.lookback,
            'forecast': self.forecast
        }, path)
    
    def load_model(self, path):
        """加载训练好的模型"""
        checkpoint = torch.load(path)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        
        # 直接设置scaler的拟合参数，而不仅仅是配置
        if checkpoint.get('scaler_mean_') is not None:
            self.scaler.mean_ = checkpoint['scaler_mean_']
            self.scaler.scale_ = checkpoint['scaler_scale_']
            self.scaler.data_min_ = checkpoint['scaler_data_min_']
            self.scaler.data_max_ = checkpoint['scaler_data_max_']
            self.scaler.data_range_ = checkpoint['scaler_data_range_']
            # 设置scaler为已拟合状态
            self.scaler.fitted_ = True
        
        self.lookback = checkpoint['lookback']
        self.forecast = checkpoint['forecast']
    
    def predict(self, historical_data):
        """使用预训练模型进行预测"""
        self.model.eval()
        
        # 归一化历史数据
        scaled_data = self.scaler.transform(historical_data)
        
        # 转换为张量
        input_tensor = torch.tensor(scaled_data[-self.lookback:], dtype=torch.float32).unsqueeze(0)
        
        with torch.no_grad():
            # 直接预测未来30分钟的每个时间步
            predictions = []
            current_input = input_tensor
            
            # 不再使用递归预测，而是直接预测所有时间步
            # 这里采用多步预测的方式
            for i in range(self.forecast):
                output = self.model(current_input)
                predictions.append(output.numpy())
                
                # 将预测结果添加到输入序列的末尾
                output_reshaped = output.unsqueeze(1)
                current_input = torch.cat([
                    current_input[:, 1:, :],
                    output_reshaped
                ], dim=1)
            
            # 合并所有预测结果
            predictions = np.concatenate(predictions, axis=0)
            
            # 反归一化预测结果
            predictions = self.scaler.inverse_transform(predictions)
        
        return predictions


class ImprovedPredictor:
    def __init__(self):
        self.model = None
        self.processor = None
        self.scaler = MinMaxScaler()
        self.lookback = 60
        self.forecast = 30
        
    def load_pretrained_model(self, model_path):
        """加载预训练模型"""
        import os
        
        if os.path.exists(model_path):
            try:
                checkpoint = torch.load(model_path)
                self.model = ImprovedGRUPredictor()
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.eval()
                
                # 直接设置scaler的拟合参数，而不仅仅是配置
                if checkpoint.get('scaler_mean_') is not None:
                    self.scaler.mean_ = checkpoint['scaler_mean_']
                    self.scaler.scale_ = checkpoint['scaler_scale_']
                    self.scaler.data_min_ = checkpoint['scaler_data_min_']
                    self.scaler.data_max_ = checkpoint['scaler_data_max_']
                    self.scaler.data_range_ = checkpoint['scaler_data_range_']
                    # 设置scaler为已拟合状态
                    self.scaler.fitted_ = True
                    print("成功加载scaler拟合参数")
                else:
                    # 如果没有保存拟合参数，需要在使用时重新拟合
                    print("未找到scaler拟合参数，将在使用时重新拟合")
                
                self.lookback = checkpoint['lookback']
                self.forecast = checkpoint['forecast']
                self.processor = ImprovedSensorDataProcessor(self.lookback, self.forecast)
                
                print(f"成功加载预训练模型: {model_path}")
                return True
            except Exception as e:
                print(f"加载模型失败: {e}")
                return False
        else:
            print("未找到预训练模型")
            return False
    
    def predict(self, greenhouse_id):
        """预测未来30分钟的传感器数据"""
        if not self.model or not self.processor:
            print("模型未加载，无法预测")
            return None
        
        # 获取历史数据
        result = self.processor.get_historical_data(greenhouse_id)
        
        if result is None:
            return None
        
        historical_data, timestamps = result
        
        # 获取最后一个时间戳
        last_time = datetime.strptime(timestamps[-1], '%Y-%m-%d %H:%M:%S')
        
        # 归一化历史数据
        scaled_data = self.scaler.transform(historical_data)
        
        # 转换为张量
        input_tensor = torch.tensor(scaled_data[-self.lookback:], dtype=torch.float32).unsqueeze(0)
        
        # 进行预测
        self.model.eval()
        predictions = []
        current_input = input_tensor
        
        with torch.no_grad():
            # 多步预测，每次预测一个时间步，然后将结果添加到输入序列
            for i in range(self.forecast):
                # 使用模型的forward方法进行预测
                output = self.model(current_input)
                predictions.append(output.numpy())
                
                # 将预测结果添加到输入序列的末尾
                output_reshaped = output.unsqueeze(1)
                current_input = torch.cat([
                    current_input[:, 1:, :],
                    output_reshaped
                ], dim=1)
            
            # 合并所有预测结果
            predictions = np.concatenate(predictions, axis=0)
            
            # 反归一化预测结果
            predictions = self.scaler.inverse_transform(predictions)
        
        # 保存预测结果
        pred_results = []
        for i in range(self.forecast):
            # 生成预测时间戳
            next_time = last_time + timedelta(minutes=i+1)
            next_time_str = next_time.strftime('%Y-%m-%d %H:%M:%S')
            
            # 保存预测结果
            pred_results.append({
                'dt': next_time_str,
                'air_temperature': float(predictions[i][0]),
                'air_moisture': float(predictions[i][1]),
                'light_intensity': float(predictions[i][2])
            })
        
        return pred_results


# 创建全局预测器实例
improved_predictor = ImprovedPredictor()
improved_predictor.load_pretrained_model('improved_gru_model_greenhouse_1.pth')
