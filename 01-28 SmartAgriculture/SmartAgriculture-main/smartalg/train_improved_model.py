from flask_models import app, db, SensorData
from improved_gru_predictor import ImprovedGRUTrainer
from datetime import datetime, timedelta
import numpy as np

# 设置Flask应用上下文
with app.app_context():
    print("正在检查现有数据...")
    
    # 检查数据量
    total_data = db.session.query(SensorData).filter(SensorData.greenhouse_id == 1).count()
    print(f"大棚1的总数据量: {total_data}")
    
    thirty_days_ago = datetime.now() - timedelta(days=30)
    thirty_days_data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == 1,
        SensorData.dt >= thirty_days_ago
    ).count()
    print(f"大棚1最近30天的数据量: {thirty_days_data}")
    
    # 检查最近的20条数据，查看数据波动情况
    recent_data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == 1
    ).order_by(SensorData.dt.desc()).limit(20).all()
    
    if recent_data:
        print("\n最近20条数据示例 (查看数据波动):")
        for data in reversed(recent_data):  # 按时间升序打印
            print(f"时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, 光照: {data.light_intensity}")
        
        # 计算数据波动情况
        temperatures = [data.air_temperature for data in recent_data]
        humidities = [data.air_moisture for data in recent_data]
        lights = [data.light_intensity for data in recent_data]
        
        temp_std = np.std(temperatures)
        humidity_std = np.std(humidities)
        light_std = np.std(lights)
        
        print(f"\n数据波动情况 (最近20条):")
        print(f"温度标准差: {temp_std:.2f}")
        print(f"湿度标准差: {humidity_std:.2f}")
        print(f"光照标准差: {light_std:.2f}")
    
    # 开始训练改进的GRU模型
    print("\n开始训练改进的GRU模型...")
    print("模型改进点:")
    print("1. 增加GRU隐藏层大小到128")
    print("2. 添加额外的全连接层")
    print("3. 使用AdamW优化器和权重衰减")
    print("4. 使用Huber损失函数")
    print("5. 添加学习率调度器")
    print("6. 梯度裁剪防止梯度爆炸")
    print("7. 改进的数据归一化策略")
    
    trainer = ImprovedGRUTrainer(greenhouse_id=1, lookback=30, forecast=30)
    
    # 如果数据量不足，调整lookback参数
    if total_data < 200:
        new_lookback = min(30, total_data // 4)
        print(f"数据量不足，调整lookback参数为: {new_lookback}")
        trainer = ImprovedGRUTrainer(greenhouse_id=1, lookback=new_lookback, forecast=30)
    
    # 训练模型，增加训练轮次
    success = trainer.train(epochs=300, batch_size=8)
    
    if success:
        model_path = "improved_gru_model_greenhouse_1.pth"
        trainer.save_model(model_path)
        print(f"\n模型训练成功！已保存到: {model_path}")
        print("重启后端服务后将自动加载该模型")
    else:
        print("\n模型训练失败，数据量可能不足")
