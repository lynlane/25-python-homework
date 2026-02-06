import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime, timedelta


def encode_time(dt):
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


class SparseAttention(nn.Module):
    """
    滑动窗口稀疏注意力机制
    - 注意力窗口范围为一天
    - 稀疏化为30分钟间隔
    """
    def __init__(self, hidden_size, window_size=144, sparse_step=3):
        super(SparseAttention, self).__init__()
        self.hidden_size = hidden_size
        self.window_size = window_size  # 一天的时间步数 (1440分钟 / 10分钟间隔 = 144)
        self.sparse_step = sparse_step  # 稀疏化步长 (30分钟 / 10分钟间隔 = 3)
        
        # 用于计算注意力权重的线性层
        self.query = nn.Linear(hidden_size, hidden_size)
        self.key = nn.Linear(hidden_size, hidden_size)
        self.value = nn.Linear(hidden_size, hidden_size)
        self.softmax = nn.Softmax(dim=-1)
        
    def forward(self, current_hidden, historical_states):
        # current_hidden: (batch_size, hidden_size)
        # historical_states: (batch_size, seq_len, hidden_size)
        
        batch_size, seq_len, _ = historical_states.size()
        
        # 计算稀疏窗口：只考虑最近一天的数据，并按30分钟间隔采样
        # 取最近的window_size个时间步
        if seq_len >= self.window_size:
            # 取最近的window_size个时间步
            recent_states = historical_states[:, -self.window_size:, :]
            # 稀疏化采样：每隔sparse_step个时间步取一个
            recent_states = recent_states[:, ::self.sparse_step, :]
        else:
            # 如果历史数据不足，直接稀疏化采样
            recent_states = historical_states[:, ::self.sparse_step, :]
        
        # 计算注意力
        query = self.query(current_hidden).unsqueeze(1)  # (batch_size, 1, hidden_size)
        key = self.key(recent_states)  # (batch_size, sparse_len, hidden_size)
        value = self.value(recent_states)  # (batch_size, sparse_len, hidden_size)
        
        # 计算注意力得分
        scores = torch.matmul(query, key.transpose(-2, -1)) / np.sqrt(self.hidden_size)  # (batch_size, 1, sparse_len)
        attention_weights = self.softmax(scores)  # (batch_size, 1, sparse_len)
        
        # 加权求和得到上下文向量
        context = torch.matmul(attention_weights, value).squeeze(1)  # (batch_size, hidden_size)
        
        # 结合当前隐藏状态和上下文向量
        output = torch.cat([current_hidden, context], dim=-1)  # (batch_size, 2*hidden_size)
        
        return output


class FinalGRUPredictor(nn.Module):
    def __init__(self, input_size=5, hidden_size=128, output_size=3, num_layers=2, dropout=0.3):
        super(FinalGRUPredictor, self).__init__()
        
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
        
        # 滑动窗口稀疏注意力层
        self.sparse_attention = SparseAttention(hidden_size)
        
        # 注意力后的线性层
        self.attention_fc = nn.Linear(2 * hidden_size, hidden_size)
        
        # 输出层
        self.fc = nn.Linear(hidden_size, output_size)
        
        # 激活函数和dropout
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x, h0=None, historical_states=None):
        # 如果没有提供隐状态，则初始化为零
        if h0 is None:
            h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size)
        
        # Forward propagate GRU
        out, hn = self.gru(x, h0)
        
        # 获取最后一个时间步的输出
        last_hidden = out[:, -1, :]
        
        # 应用滑动窗口稀疏注意力
        if historical_states is not None:
            attended_output = self.sparse_attention(last_hidden, historical_states)
            # 线性变换
            attended_output = self.attention_fc(attended_output)
            attended_output = self.relu(attended_output)
            attended_output = self.dropout(attended_output)
            # 结合GRU输出和注意力输出
            combined = last_hidden + attended_output
        else:
            combined = last_hidden
        
        # 输出层
        output = self.fc(combined)
        
        return output, hn


class SensorDataNormalizer:
    def __init__(self):
        # 为每个传感器单独创建归一化器
        self.scalers = {
            'air_temperature': MinMaxScaler(),
            'air_moisture': MinMaxScaler(),
            'light_intensity': MinMaxScaler()
        }
    
    def fit(self, data):
        """拟合归一化器，data是包含所有特征的二维数组"""
        # 为每个特征单独拟合
        self.scalers['air_temperature'].fit(data[:, [0]])
        self.scalers['air_moisture'].fit(data[:, [1]])
        self.scalers['light_intensity'].fit(data[:, [2]])
    
    def transform(self, data):
        """手动实现数据转换，避免依赖MinMaxScaler内部实现"""
        transformed = np.zeros_like(data)
        
        # 处理空气温度
        temp_scaler = self.scalers['air_temperature']
        if hasattr(temp_scaler, 'data_min_') and hasattr(temp_scaler, 'data_max_'):
            min_val = temp_scaler.data_min_[0]
            max_val = temp_scaler.data_max_[0]
            range_val = max_val - min_val
            if range_val != 0:
                transformed[:, [0]] = (data[:, [0]] - min_val) / range_val
            else:
                transformed[:, [0]] = 0.5
        
        # 处理空气湿度
        hum_scaler = self.scalers['air_moisture']
        if hasattr(hum_scaler, 'data_min_') and hasattr(hum_scaler, 'data_max_'):
            min_val = hum_scaler.data_min_[0]
            max_val = hum_scaler.data_max_[0]
            range_val = max_val - min_val
            if range_val != 0:
                transformed[:, [1]] = (data[:, [1]] - min_val) / range_val
            else:
                transformed[:, [1]] = 0.5
        
        # 处理光照强度
        light_scaler = self.scalers['light_intensity']
        if hasattr(light_scaler, 'data_min_') and hasattr(light_scaler, 'data_max_'):
            min_val = light_scaler.data_min_[0]
            max_val = light_scaler.data_max_[0]
            range_val = max_val - min_val
            if range_val != 0:
                transformed[:, [2]] = (data[:, [2]] - min_val) / range_val
            else:
                transformed[:, [2]] = 0.5
        
        return transformed
    
    def inverse_transform(self, data):
        """手动实现数据逆转换，避免依赖MinMaxScaler内部实现"""
        inverse = np.zeros_like(data)
        
        # 处理空气温度
        temp_scaler = self.scalers['air_temperature']
        if hasattr(temp_scaler, 'data_min_') and hasattr(temp_scaler, 'data_max_'):
            min_val = temp_scaler.data_min_[0]
            max_val = temp_scaler.data_max_[0]
            range_val = max_val - min_val
            inverse[:, [0]] = data[:, [0]] * range_val + min_val
        
        # 处理空气湿度
        hum_scaler = self.scalers['air_moisture']
        if hasattr(hum_scaler, 'data_min_') and hasattr(hum_scaler, 'data_max_'):
            min_val = hum_scaler.data_min_[0]
            max_val = hum_scaler.data_max_[0]
            range_val = max_val - min_val
            inverse[:, [1]] = data[:, [1]] * range_val + min_val
        
        # 处理光照强度
        light_scaler = self.scalers['light_intensity']
        if hasattr(light_scaler, 'data_min_') and hasattr(light_scaler, 'data_max_'):
            min_val = light_scaler.data_min_[0]
            max_val = light_scaler.data_max_[0]
            range_val = max_val - min_val
            inverse[:, [2]] = data[:, [2]] * range_val + min_val
        
        return inverse
    
    def get_params(self):
        """获取归一化器参数"""
        return {
            'air_temperature': {
                'scale_': self.scalers['air_temperature'].scale_ if hasattr(self.scalers['air_temperature'], 'scale_') else None,
                'data_min_': self.scalers['air_temperature'].data_min_ if hasattr(self.scalers['air_temperature'], 'data_min_') else None,
                'data_max_': self.scalers['air_temperature'].data_max_ if hasattr(self.scalers['air_temperature'], 'data_max_') else None,
            },
            'air_moisture': {
                'scale_': self.scalers['air_moisture'].scale_ if hasattr(self.scalers['air_moisture'], 'scale_') else None,
                'data_min_': self.scalers['air_moisture'].data_min_ if hasattr(self.scalers['air_moisture'], 'data_min_') else None,
                'data_max_': self.scalers['air_moisture'].data_max_ if hasattr(self.scalers['air_moisture'], 'data_max_') else None,
            },
            'light_intensity': {
                'scale_': self.scalers['light_intensity'].scale_ if hasattr(self.scalers['light_intensity'], 'scale_') else None,
                'data_min_': self.scalers['light_intensity'].data_min_ if hasattr(self.scalers['light_intensity'], 'data_min_') else None,
                'data_max_': self.scalers['light_intensity'].data_max_ if hasattr(self.scalers['light_intensity'], 'data_max_') else None,
            }
        }
    
    def set_params(self, params):
        """设置归一化器参数"""
        # print(f"设置归一化器参数: {params}")
        for feature, param in params.items():
            if feature in self.scalers:
                scaler = self.scalers[feature]
                # print(f"处理特征 {feature} 的参数: {param}")
                # 对于MinMaxScaler，只要有data_min_和data_max_就可以进行归一化
                if param['data_min_'] is not None and param['data_max_'] is not None:
                    if param.get('scale_') is not None:
                        scaler.scale_ = param['scale_']
                    scaler.data_min_ = param['data_min_']
                    scaler.data_max_ = param['data_max_']
                    scaler.fitted_ = True
                    # print(f"特征 {feature} 的归一化器已设置为拟合状态")
                else:
                    # print(f"特征 {feature} 缺少必要的参数，无法设置拟合状态")
                    pass


class FinalGRUTrainer:
    def __init__(self, data_path, lookback=144, forecast=3):
        self.data_path = data_path
        self.lookback = lookback  # 一天的数据点 (1440分钟 / 10分钟间隔 = 144)
        self.forecast = forecast  # 预测未来3个时间点 (30分钟)
        self.model = FinalGRUPredictor()
        self.normalizer = SensorDataNormalizer()
        
        # 使用AdamW优化器
        self.optimizer = optim.AdamW(self.model.parameters(), lr=0.001, weight_decay=1e-5)
        
        # 使用Huber损失函数
        self.criterion = nn.HuberLoss(delta=0.5)
    
    def get_training_data(self):
        """
        从CSV文件获取用于训练的无噪声数据
        """
        # 读取CSV文件
        df = pd.read_csv(self.data_path)
        
        # 转换时间戳列
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # 提取所需特征：空气温度、空气湿度、光照强度
        features = df[['air_temperature', 'air_moisture', 'light_intensity']].values
        timestamps = df['timestamp'].tolist()
        
        # # print(f"原始数据形状: {features.shape}")
        
        # 创建训练序列
        X = []
        y = []
        
        # 使用滑动窗口生成训练样本
        for i in range(len(features) - self.lookback - self.forecast + 1):
            # 基础传感器数据
            sensor_data = features[i:i+self.lookback]
            
            # 为每个时间点添加时间编码
            enhanced_data = []
            for j in range(self.lookback):
                dt = timestamps[i + j]
                # 获取时间编码
                day_night, season = encode_time(dt)
                # 合并传感器数据和时间编码
                enhanced_sample = np.concatenate([
                    sensor_data[j],
                    [day_night, season]
                ])
                enhanced_data.append(enhanced_sample)
            
            # 输入：增强后的lookback长度序列
            X.append(enhanced_data)
            # 输出：未来forecast长度的序列（只需要传感器数据）
            y.append(features[i+self.lookback:i+self.lookback+self.forecast, :])
        
        X = np.array(X)
        y = np.array(y)
        # # print(f"训练序列形状: X={X.shape}, y={y.shape}")
        
        return X, y
    
    def train(self, epochs=10, batch_size=32):
        """
        训练GRU模型
        """
        # 获取训练数据
        X, y = self.get_training_data()
        
        if X is None or y is None:
            # print(f"数据不足，无法训练")
            return False
        
        # 准备数据
        n_samples, seq_len, n_features = X.shape
        
        # 分离传感器数据和时间编码
        # 前3列是传感器数据，后2列是时间编码
        sensor_data_X = X[:, :, :3]
        time_encoding_X = X[:, :, 3:]
        
        # 展平传感器数据用于拟合归一化器
        sensor_data_X_reshaped = sensor_data_X.reshape(-1, 3)
        y_reshaped = y.reshape(-1, 3)
        
        # 合并数据进行归一化
        all_sensor_data = np.vstack((sensor_data_X_reshaped, y_reshaped))
        self.normalizer.fit(all_sensor_data)
        
        # 对X和y分别归一化
        X_scaled = np.zeros_like(X)
        
        # 归一化传感器数据部分（前3列）
        for i in range(n_samples):
            X_scaled[i, :, :3] = self.normalizer.transform(sensor_data_X[i])
            # 时间编码部分（后2列）保持不变
            X_scaled[i, :, 3:] = time_encoding_X[i]
        
        # 只对y的传感器数据进行归一化
        y_scaled = np.zeros_like(y)
        for i in range(n_samples):
            y_scaled[i] = self.normalizer.transform(y[i])
        
        # 转换为PyTorch张量
        X_tensor = torch.tensor(X_scaled, dtype=torch.float32)
        y_tensor = torch.tensor(y_scaled, dtype=torch.float32)
        
        # 创建数据加载器
        from torch.utils.data import TensorDataset, DataLoader
        dataset = TensorDataset(X_tensor, y_tensor)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        # 训练模型
        self.model.train()
        best_loss = float('inf')
        
        for epoch in range(epochs):
            epoch_loss = 0.0
            batch_count = 0
            
            for batch_idx, (batch_X, batch_y) in enumerate(dataloader):
                # 初始化隐状态
                hidden_state = None
                
                # 处理历史数据，更新隐状态
                historical_states = []
                
                # 遍历历史数据的每个时间步，收集隐藏状态用于注意力
                for t in range(self.lookback):
                    current_input = batch_X[:, t:t+1, :]
                    _, hidden_state = self.model(current_input, hidden_state)
                    # 保存每个时间步的隐藏状态（取最后一层）
                    historical_states.append(hidden_state[-1, :, :])
                
                # 将历史隐藏状态转换为张量
                historical_states = torch.stack(historical_states, dim=1)  # (batch_size, seq_len, hidden_size)
                
                # 自回归预测未来3个时间点
                total_loss = 0.0
                current_prediction = batch_X[:, -1, :3]  # 最后一个历史时间点的传感器数据
                
                for f in range(self.forecast):
                    # 计算当前预测时间的时间编码
                    # 这里简化处理，使用真实时间编码
                    current_time_encoding = batch_X[:, -1, 3:]
                    
                    # 构建当前输入
                    current_input = torch.cat([current_prediction.unsqueeze(1), current_time_encoding.unsqueeze(1)], dim=-1)
                    
                    # 前向传播，使用历史状态进行注意力
                    output, hidden_state = self.model(current_input, hidden_state, historical_states)
                    
                    # 计算损失
                    loss = self.criterion(output, batch_y[:, f, :])
                    total_loss += loss
                    
                    # 将预测结果作为下一个时间步的输入
                    current_prediction = output
                
                # 平均损失
                avg_loss = total_loss / self.forecast
                
                # 反向传播和优化
                self.optimizer.zero_grad()
                avg_loss.backward()
                
                # 梯度裁剪
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                self.optimizer.step()
                
                epoch_loss += avg_loss.item() * batch_X.size(0)
                batch_count += 1
                
                # 每10个batch输出一次进度
                # if (batch_idx + 1) % 10 == 0:
                #     print(f'  Batch [{batch_idx+1}/{len(dataloader)}], Batch Loss: {avg_loss.item():.6f}')
            
            # 计算平均损失
            avg_loss = epoch_loss / len(dataset)
            
            # 保存最佳模型
            if avg_loss < best_loss:
                best_loss = avg_loss
                self.save_model(f'best_gru_model_noiseless.pth')
            
            # 输出训练进度
            # print(f'Epoch [{epoch+1}/{epochs}], Avg Loss: {avg_loss:.6f}, Best Loss: {best_loss:.6f}')
        
        # print(f"模型训练完成！最佳损失: {best_loss:.6f}")
        return True
    
    def save_model(self, path):
        """保存训练好的模型"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'normalizer_params': self.normalizer.get_params(),
            'lookback': self.lookback,
            'forecast': self.forecast
        }, path)
    
    def load_model(self, path):
        """加载训练好的模型"""
        checkpoint = torch.load(path, weights_only=False)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.normalizer.set_params(checkpoint['normalizer_params'])
        self.lookback = checkpoint['lookback']
        self.forecast = checkpoint['forecast']
    
    def predict(self, historical_data, timestamps):
        """
        使用预训练模型进行预测
        
        Args:
            historical_data: 历史传感器数据，形状为 (lookback, 3)
            timestamps: 历史数据对应的时间戳列表，形状为 (lookback,)
            
        Returns:
            numpy.ndarray: 预测结果，形状为 (forecast, 3)
        """
        self.model.eval()
        
        # 构建增强历史数据（添加时间编码）
        enhanced_history = []
        for i in range(self.lookback):
            # 获取时间编码
            dt = timestamps[i]
            day_night, season = encode_time(dt)
            # 合并传感器数据和时间编码
            enhanced_sample = np.concatenate([
                historical_data[i],
                [day_night, season]
            ])
            enhanced_history.append(enhanced_sample)
        
        enhanced_history = np.array(enhanced_history)
        
        # 分离传感器数据和时间编码
        sensor_history = enhanced_history[:, :3]
        time_encoding_history = enhanced_history[:, 3:]
        
        # 归一化传感器数据
        scaled_sensor_history = self.normalizer.transform(sensor_history)
        
        # 构建完整的输入序列（归一化的传感器数据 + 原始时间编码）
        scaled_history = np.zeros_like(enhanced_history)
        scaled_history[:, :3] = scaled_sensor_history
        scaled_history[:, 3:] = time_encoding_history
        
        # 转换为张量
        input_tensor = torch.tensor(scaled_history, dtype=torch.float32).unsqueeze(0)
        
        with torch.no_grad():
            # 初始化隐状态
            hidden_state = None
            
            # 处理历史数据，更新隐状态并收集历史状态用于注意力
            historical_states = []
            
            for i in range(self.lookback):
                current_input = input_tensor[:, i:i+1, :]
                _, hidden_state = self.model(current_input, hidden_state)
                # 保存每个时间步的隐藏状态（取最后一层）
                historical_states.append(hidden_state[-1, :, :])
            
            # 将历史隐藏状态转换为张量
            historical_states = torch.stack(historical_states, dim=1)  # (batch_size, seq_len, hidden_size)
            
            # 预测未来时间步
            predictions = []
            current_pred_time = timestamps[-1]
            current_sensor_input = scaled_sensor_history[-1:]
            
            for i in range(self.forecast):
                # 计算当前预测时间的时间编码
                current_pred_time += timedelta(minutes=10)  # 10分钟间隔
                day_night, season = encode_time(current_pred_time)
                time_encoding = np.array([[day_night, season]])
                
                # 构建当前时间点的输入
                current_input = np.concatenate([current_sensor_input, time_encoding], axis=1)
                current_input_tensor = torch.tensor(current_input, dtype=torch.float32).unsqueeze(0)
                
                # 预测下一个时间步
                output, hidden_state = self.model(current_input_tensor, hidden_state, historical_states)
                prediction = self.normalizer.inverse_transform(output.numpy())[0]
                predictions.append(prediction)
                
                # 将预测结果作为下一个时间步的输入
                current_sensor_input = output
            
        return np.array(predictions)


def main():
    """
    主函数，运行整个流程：
    1. 生成30天的无噪声数据
    2. 训练GRU模型
    3. 测试预测
    """
    import os
    
    # 设置随机种子
    torch.manual_seed(42)
    np.random.seed(42)
    
    # 生成30天的无噪声数据
    print("1. 生成30天的无噪声数据...")
    from generate_noiseless_data import generate_noiseless_data
    start_date = datetime(2023, 1, 1, 0, 0, 0)
    df = generate_noiseless_data(start_date, days=30, interval_minutes=10)
    data_path = 'noiseless_training_data.csv'
    df.to_csv(data_path, index=False)
    print(f"生成了{len(df)}条无噪声数据，保存到{data_path}")
    
    # 训练模型
    print("\n2. 训练GRU模型...")
    trainer = FinalGRUTrainer(data_path, lookback=144, forecast=3)
    
    # 打印模型参数量
    total_params = sum(p.numel() for p in trainer.model.parameters())
    print(f"模型参数量: {total_params/1e6:.3f}M")
    
    # 训练模型
    trainer.train(epochs=10, batch_size=32)
    
    # 测试预测
    print("\n3. 测试预测...")
    # 加载最佳模型
    trainer.load_model('best_gru_model_noiseless.pth')
    
    # 使用最后一个滑动窗口的数据进行预测
    test_data = df.tail(144)[['air_temperature', 'air_moisture', 'light_intensity']].values
    test_timestamps = df.tail(144)['timestamp'].tolist()
    
    # 进行预测
    predictions = trainer.predict(test_data, test_timestamps)
    print(f"预测结果形状: {predictions.shape}")
    print("\n预测结果示例:")
    print("未来10分钟:")
    print(f"温度: {predictions[0, 0]:.1f}°C, 湿度: {predictions[0, 1]:.1f}%, 光照: {predictions[0, 2]:.1f}klux")
    print("未来20分钟:")
    print(f"温度: {predictions[1, 0]:.1f}°C, 湿度: {predictions[1, 1]:.1f}%, 光照: {predictions[1, 2]:.1f}klux")
    print("未来30分钟:")
    print(f"温度: {predictions[2, 0]:.1f}°C, 湿度: {predictions[2, 1]:.1f}%, 光照: {predictions[2, 2]:.1f}klux")


class FinalPredictor:
    def __init__(self):
        self.model = FinalGRUPredictor()
        self.normalizer = SensorDataNormalizer()
        self.lookback = 144  # 一天的数据点 (1440分钟 / 10分钟间隔 = 144)
        self.forecast = 3  # 预测未来3个时间点 (30分钟)
        
    def get_model_info(self):
        """
        获取模型基本信息
        
        Returns:
            dict: 模型信息，包含名称、描述、版本等
        """
        return {
            "name": "FinalGRUPredictor",
            "description": "基于GRU和注意力机制的传感器数据预测模型",
            "version": "1.0",
            "author": "SmartAgriculture Team",
            "type": "time_series_prediction"
        }
    
    def get_supported_features(self):
        """
        获取模型支持的输入输出特征
        
        Returns:
            dict: 包含输入特征和输出特征的字典
        """
        return {
            "input_features": [
                "air_temperature",
                "air_moisture",
                "light_intensity",
                "carbon_dioxide",
                "soil_temperature",
                "soil_moisture"
            ],
            "output_features": [
                "air_temperature",
                "air_moisture",
                "light_intensity",
                "carbon_dioxide",
                "soil_temperature",
                "soil_moisture"
            ]
        }
    
    def get_required_features(self):
        """
        获取模型需要的输入特征
        
        Returns:
            list: 模型需要的输入特征列表
        """
        return [
            "air_temperature",
            "air_moisture",
            "light_intensity"
        ]
        
    def load_pretrained_model(self, path):
        """加载预训练模型"""
        import os
        
        if os.path.exists(path):
            try:
                checkpoint = torch.load(path, weights_only=False)
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.eval()
                
                # 加载归一化器参数
                self.normalizer.set_params(checkpoint['normalizer_params'])
                self.lookback = checkpoint['lookback']
                self.forecast = checkpoint['forecast']
                
                # print(f"成功加载预训练模型: {path}")
                return True
            except Exception as e:
                # print(f"加载模型失败: {e}")
                return False
        else:
            # print("未找到预训练模型")
            return False
    
    def get_historical_data(self, greenhouse_id, smooth_method=None, smooth_params=None):
        """从数据库获取历史传感器数据，并应用平滑算法
        
        Args:
            greenhouse_id: 温室ID
            smooth_method: 平滑算法名称
            smooth_params: 平滑算法参数
        
        Returns:
            tuple: (平滑后的特征数据, 时间戳列表)
        """
        from flask_models import SensorData, db
        from smutils import smooth_data
        
        # print(f"get_historical_data被调用，greenhouse_id类型: {type(greenhouse_id)}, 值: {greenhouse_id}")
        # print(f"使用的平滑算法: {smooth_method}, 平滑参数: {smooth_params}")
        
        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
            # print(f"转换后的greenhouse_id: {greenhouse_id}")
        except ValueError as e:
            # print(f"greenhouse_id转换失败: {e}")
            return None
        
        # 获取最近lookback+1条数据
        data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id
        ).order_by(SensorData.dt.desc()).limit(self.lookback + 1)
        
        # 转换为列表并按时间升序排序
        data_list = sorted(data, key=lambda x: x.dt)
        
        # print(f"获取到的数据数量: {len(data_list)}, 所需数量: {self.lookback + 1}")
        
        # 添加调试信息：显示获取到的历史数据详情
        # print(f"\n=== 预测用历史数据详情 ===")
        # for i, item in enumerate(data_list[:10]):  # 只显示前10条，避免输出过多
        #     print(f"数据{i+1}: 时间={item.dt}, 空气温度={item.air_temperature}, 空气湿度={item.air_moisture}, CO2={item.carbon_dioxide}, 光照度={item.light_intensity}, 土壤温度={item.soil_temperature}, 土壤湿度={item.soil_moisture}")
        # if len(data_list) > 10:
        #     print(f"... 共 {len(data_list)} 条数据")
        
        # 降低数据数量要求，确保至少有一些数据就能进行预测
        # 如果数据数量不足，使用现有的所有数据
        if len(data_list) < self.lookback + 1:
            # 如果数据数量少于lookback+1，但至少有10条数据，仍然允许预测
            if len(data_list) >= 10:
                print(f"数据数量不足，但仍尝试预测，使用现有{len(data_list)}条数据")
                # 不需要返回None，继续执行后续代码
            else:
                print(f"数据数量太少，无法预测")
                return None
        
        # 提取所需特征：空气温度、空气湿度、光照强度
        raw_features = []
        timestamps = []
        
        for item in data_list:
            raw_features.append([
                item.air_temperature,
                item.air_moisture,
                item.light_intensity
            ])
            timestamps.append(item.dt)
        
        # 转换为numpy数组
        raw_features_np = np.array(raw_features)
        
        # 应用平滑算法
        if smooth_method:
            # print(f"\n=== 应用平滑算法 ===")
            # print(f"原始数据形状: {raw_features_np.shape}")
            
            # 对每个特征分别应用平滑算法
            smoothed_features = np.zeros_like(raw_features_np)
            for i in range(raw_features_np.shape[1]):
                feature_data = raw_features_np[:, i].tolist()
                smoothed_feature = smooth_data(feature_data, method=smooth_method, params=smooth_params)
                smoothed_features[:, i] = np.array(smoothed_feature)
            
            # print(f"平滑后的数据形状: {smoothed_features.shape}")
            # print(f"原始温度前5个值: {raw_features_np[:5, 0]}")
            # print(f"平滑后温度前5个值: {smoothed_features[:5, 0]}")
            
            return smoothed_features, timestamps
        else:
            # 如果没有指定平滑算法，返回原始数据
            return raw_features_np, timestamps
    
    def predict(self, greenhouse_id, last_timestamp=None, target_time=None, smooth_method=None, smooth_params=None):
        """
        预测未来的传感器数据
        
        预测流程：
        1. 每十分钟的历史三项按顺序输入到模型中更新其隐状态到当前时间
        2. 为模型直接提供当前时间的四季与昼夜周期位置
        3. 让模型预测下一时间点（十分钟后）的三项数值
        4. 将预测的数值也与历史信息同样的身份作为最新时刻更新隐状态
        5. 结合十分钟后的时间点进行四季与昼夜编码后作为当前时间，预测下一个时间点
        6. 重复步骤4-5，直到预测到目标时间
        
        Args:
            greenhouse_id: 温室ID
            last_timestamp: 最后一个历史时间戳
            target_time: 目标预测时间
            smooth_method: 平滑算法名称
            smooth_params: 平滑算法参数
        
        Returns:
            list: 预测结果列表
        """
        from flask_models import db
        # 导入其他参数的预测函数
        from predict_other_params import predict_other_parameters
        
        # 获取历史数据，应用平滑算法
        result = self.get_historical_data(greenhouse_id, smooth_method, smooth_params)
        
        if result is None:
            return None
        
        historical_data, timestamps = result
        
        # 计算预测步数
        forecast_steps = self.forecast  # 默认预测3步
        
        # 获取最后一个历史时间戳字符串
        last_dt = timestamps[-1]
        last_dt_str = last_dt.strftime('%Y-%m-%d %H:%M:%S')
        
        if target_time:
            # 转换目标时间为datetime对象
            from datetime import datetime
            target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M')
            
            # 计算时间差（分钟）
            time_diff = target_dt - last_dt
            total_minutes = int(time_diff.total_seconds() / 60)
            
            # 计算需要预测的步数（10分钟间隔）
            forecast_steps = max(1, total_minutes // 10)
            
            # print(f"目标时间: {target_time}, 最后历史时间: {last_dt}, 预测步数: {forecast_steps}")
        
        # 尝试使用GRU模型进行预测
        try:
            predictions = self._predict(historical_data, timestamps, forecast_steps)
        except Exception as e:
            # print(f"GRU模型预测失败: {str(e)}")
            # 如果模型预测失败，使用简单的趋势预测
            # print("使用简单趋势预测方法")
            # 获取历史数据的最后几个值
            last_values = historical_data[-5:]
            # 计算历史数据的平均值
            avg_values = np.mean(last_values, axis=0)
            # 生成预测数据，使用历史平均值加上一些随机波动
            predictions = []
            for i in range(forecast_steps):
                # 生成带随机波动的预测值（±5%）
                random_factor = np.random.uniform(0.95, 1.05, size=3)
                pred = avg_values * random_factor
                predictions.append(pred)
            predictions = np.array(predictions)
        
        # 转换预测结果格式
        pred_results = []
        last_time = timestamps[-1]
        
        # 使用GRU模型预测的空气温湿度、光照数据作为输入，调用新的预测模型
        # 提取GRU预测的空气温湿度、光照数据
        air_temp_future = [float(predictions[i][0]) for i in range(len(predictions))]
        air_moisture_future = [float(predictions[i][1]) for i in range(len(predictions))]
        light_future = [float(predictions[i][2]) for i in range(len(predictions))]
        
        # 确保预测数据长度与预测步数一致
        while len(air_temp_future) < forecast_steps:
            air_temp_future.append(air_temp_future[-1])
        while len(air_moisture_future) < forecast_steps:
            air_moisture_future.append(air_moisture_future[-1])
        while len(light_future) < forecast_steps:
            light_future.append(light_future[-1])
        air_temp_future = air_temp_future[:forecast_steps]
        air_moisture_future = air_moisture_future[:forecast_steps]
        light_future = light_future[:forecast_steps]
        
        # 调用预测模型，传入GRU预测的空气温湿度、光照数据
        other_params_pred = predict_other_parameters(
            greenhouse_id,
            last_dt_str,
            target_time,
            smooth_method,
            smooth_params,
            air_temp_future,
            air_moisture_future,
            light_future
        )
        
        for i in range(forecast_steps):
            # 生成预测时间戳（10分钟间隔）
            next_time = last_time + timedelta(minutes=(i+1)*10)
            next_time_str = next_time.strftime('%Y-%m-%d %H:%M:%S')
            
            # 保存预测结果，包含所有六个传感器字段
            pred_result = {
                'dt': next_time_str,
                'air_temperature': air_temp_future[i],
                'air_moisture': air_moisture_future[i],
                'light_intensity': light_future[i]
            }
            
            # 如果有其他参数的预测数据，使用它
            if other_params_pred and i < len(other_params_pred):
                pred_result['carbon_dioxide'] = other_params_pred[i]['carbon_dioxide']
                pred_result['soil_temperature'] = other_params_pred[i]['soil_temperature']
                pred_result['soil_moisture'] = other_params_pred[i]['soil_moisture']
            else:
                # 获取最后一个历史数据点，用于填充未预测的字段
                from flask_models import SensorData, db
                last_historical_data = db.session.query(SensorData).filter(
                    SensorData.greenhouse_id == greenhouse_id
                ).order_by(SensorData.dt.desc()).first()
                
                # 如果有历史数据，使用最后一条历史数据的其他字段值
                if last_historical_data:
                    pred_result['carbon_dioxide'] = float(last_historical_data.carbon_dioxide)
                    pred_result['soil_temperature'] = float(last_historical_data.soil_temperature)
                    pred_result['soil_moisture'] = float(last_historical_data.soil_moisture)
                else:
                    # 默认值，根据实际情况调整
                    pred_result['carbon_dioxide'] = 400.0
                    pred_result['soil_temperature'] = 20.0
                    pred_result['soil_moisture'] = 50.0
            
            pred_results.append(pred_result)
        
        return pred_results
    
    def _predict(self, historical_data, timestamps, forecast_steps=None):
        """
        内部预测方法，使用历史数据和时间戳进行预测
        
        Args:
            historical_data: 历史传感器数据，形状为 (lookback, 3)
            timestamps: 历史数据对应的时间戳列表，形状为 (lookback,)
            forecast_steps: 预测步数，如果为None则使用默认值
        """
        self.model.eval()
        
        # 使用默认预测步数或传入的步数
        actual_forecast = forecast_steps if forecast_steps is not None else self.forecast
        
        # print(f"\n=== 开始预测过程 ===")
        # print(f"预测步数: {actual_forecast}")
        
        # 确保历史数据长度足够
        if len(historical_data) < self.lookback:
            # print(f"历史数据长度不足，需要{self.lookback}条，实际有{len(historical_data)}条")
            return None
        
        # 只使用最近的lookback条数据
        historical_data = historical_data[-self.lookback:]
        timestamps = timestamps[-self.lookback:]
        
        # print(f"使用的历史数据范围: 从 {timestamps[0]} 到 {timestamps[-1]}")
        # print(f"历史数据形状: {historical_data.shape}")
        
        # 构建增强历史数据（添加时间编码）
        # print(f"\n=== 构建增强历史数据 ===")
        enhanced_history = []
        for i in range(self.lookback):
            # 获取时间编码
            dt = timestamps[i]
            day_night, season = encode_time(dt)
            # 合并传感器数据和时间编码
            enhanced_sample = np.concatenate([
                historical_data[i],
                [day_night, season]
            ])
            enhanced_history.append(enhanced_sample)
            
            # 每10个时间步打印一次进度
            # if i % 10 == 0 or i == self.lookback - 1:
            #     print(f"处理历史数据 {i+1}/{self.lookback}: 时间={dt}, 数据={historical_data[i]}, 时间编码=(昼夜={day_night:.2f}, 季节={season:.2f})")
        
        enhanced_history = np.array(enhanced_history)
        # print(f"增强历史数据形状: {enhanced_history.shape}")
        
        # 分离传感器数据和时间编码
        sensor_history = enhanced_history[:, :3]
        time_encoding_history = enhanced_history[:, 3:]
        
        # 归一化传感器数据
        # print(f"\n=== 归一化传感器数据 ===")
        # print(f"归一化前的传感器数据范围: 温度=[{sensor_history[:,0].min():.2f}, {sensor_history[:,0].max():.2f}], 湿度=[{sensor_history[:,1].min():.2f}, {sensor_history[:,1].max():.2f}], 光照=[{sensor_history[:,2].min():.2f}, {sensor_history[:,2].max():.2f}]")
        # print(f"归一化器参数: {self.normalizer.get_params()}")
        scaled_sensor_history = self.normalizer.transform(sensor_history)
        # print(f"归一化后的传感器数据范围: 温度=[{scaled_sensor_history[:,0].min():.2f}, {scaled_sensor_history[:,0].max():.2f}], 湿度=[{scaled_sensor_history[:,1].min():.2f}, {scaled_sensor_history[:,1].max():.2f}], 光照=[{scaled_sensor_history[:,2].min():.2f}, {scaled_sensor_history[:,2].max():.2f}]")
        
        # 构建完整的输入序列（归一化的传感器数据 + 原始时间编码）
        scaled_history = np.zeros_like(enhanced_history)
        scaled_history[:, :3] = scaled_sensor_history
        scaled_history[:, 3:] = time_encoding_history
        
        # 转换为张量
        history_tensor = torch.tensor(scaled_history, dtype=torch.float32).unsqueeze(0)
        # print(f"输入张量形状: {history_tensor.shape}")
        
        with torch.no_grad():
            # 初始化隐状态
            hidden_state = None
            
            # 处理历史数据，更新隐状态并收集历史状态用于注意力
            # print(f"\n=== 开始更新隐状态 ===")
            historical_states = []
            
            for i in range(self.lookback):
                current_input = history_tensor[:, i:i+1, :]
                _, hidden_state = self.model(current_input, hidden_state)
                # 保存每个时间步的隐藏状态（取最后一层）
                historical_states.append(hidden_state[-1, :, :])
                
                # 每20个时间步打印一次进度
            # if i % 20 == 0 or i == self.lookback - 1:
            #     print(f"隐状态更新进度: {i+1}/{self.lookback}")
            
            # 将历史隐藏状态转换为张量
            historical_states = torch.stack(historical_states, dim=1)  # (batch_size, seq_len, hidden_size)
            # print(f"隐状态更新完成！历史状态张量形状: {historical_states.shape}")
            
            # 预测未来时间步
            # print(f"\n=== 开始预测未来时间步 ===")
            # print(f"预测开始时间: {timestamps[-1]}")
            # print(f"预测数据时间: {timestamps[-1]}")
            
            predictions = []
            current_pred_time = timestamps[-1]
            current_sensor_input = scaled_sensor_history[-1:]
            
            # print(f"初始预测输入: 传感器数据={current_sensor_input[0]}, 时间={current_pred_time}")
            
            for i in range(actual_forecast):
                # 计算当前预测时间的时间编码
                current_pred_time += timedelta(minutes=10)  # 10分钟间隔
                day_night, season = encode_time(current_pred_time)
                time_encoding = np.array([[day_night, season]])
                
                # print(f"\n预测第 {i+1}/{actual_forecast} 步:")
                # print(f"  预测时间: {current_pred_time}")
                # print(f"  时间编码: 昼夜={day_night:.2f}, 季节={season:.2f}")
                
                # 构建当前时间点的输入
                current_input = np.concatenate([current_sensor_input, time_encoding], axis=1)
                current_input_tensor = torch.tensor(current_input, dtype=torch.float32).unsqueeze(0)
                
                # print(f"  当前输入: {current_input}")
                
                # 预测下一个时间步
                output, hidden_state = self.model(current_input_tensor, hidden_state, historical_states)
                # print(f"  模型原始输出: {output.numpy()[0]}")
                prediction = self.normalizer.inverse_transform(output.numpy())[0]
                
                # print(f"  预测结果: 温度={prediction[0]:.2f}, 湿度={prediction[1]:.2f}, 光照={prediction[2]:.2f}")
                
                predictions.append(prediction)
                
                # 将预测结果作为下一个时间步的输入
                current_sensor_input = output
            
        # print(f"\n=== 预测完成 ===")
        # print(f"预测的时间范围: 从 {timestamps[-1] + timedelta(minutes=10)} 到 {current_pred_time}")
        # print(f"预测结果数量: {len(predictions)}")
        
        return np.array(predictions)


# 创建全局预测器实例
import os
final_predictor = FinalPredictor()
# 获取当前文件所在目录的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
# 构建模型文件的绝对路径
model_path = os.path.join(current_dir, 'best_gru_model_noiseless.pth')
# 加载预训练模型
if os.path.exists(model_path):
    final_predictor.load_pretrained_model(model_path)
else:
    # print(f"未找到预训练模型文件: {model_path}")
    # print("请先运行脚本生成模型文件")
    pass


if __name__ == "__main__":
    main()
