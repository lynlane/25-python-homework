from flask_models import app, db, SensorData
from gru_trainer import GRUTrainer
from datetime import datetime, timedelta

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
    
    # 检查最近的10条数据
    recent_data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == 1
    ).order_by(SensorData.dt.desc()).limit(10).all()
    
    if recent_data:
        print("\n最近10条数据示例:")
        for data in reversed(recent_data):  # 按时间升序打印
            print(f"时间: {data.dt}, 温度: {data.air_temperature}, 湿度: {data.air_moisture}, 光照: {data.light_intensity}")
    
    # 开始训练模型
    print("\n开始训练GRU模型...")
    trainer = GRUTrainer(greenhouse_id=1, lookback=60, forecast=30)
    
    # 如果数据量不足，调整lookback参数
    if total_data < 100:
        print(f"数据量不足，调整lookback参数为: {total_data // 2}")
        trainer.lookback = max(10, total_data // 2)
    
    success = trainer.train(epochs=50)
    
    if success:
        model_path = "gru_model_greenhouse_1.pth"
        trainer.save_model(model_path)
        print(f"\n模型训练成功！已保存到: {model_path}")
        print("重启后端服务后将自动加载该模型")
    else:
        print("\n模型训练失败，数据量可能不足")
