from flask_models import SensorData, db, app
from final_gru_predictor import final_predictor

# 在Flask应用上下文中运行
with app.app_context():
    # 检查当前lookback值
    print(f"当前lookback值: {final_predictor.lookback}")
    
    # 检查数据库中传感器数据的数量
    greenhouse_id = 1  # 假设使用大棚ID为1
    data_count = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == greenhouse_id
    ).count()
    print(f"数据库中大棚 {greenhouse_id} 的传感器数据数量: {data_count}")
    
    # 检查最近lookback+1条数据的实际情况
    data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == greenhouse_id
    ).order_by(SensorData.dt.desc()).limit(final_predictor.lookback + 1)
    
    # 转换为列表并按时间升序排序
    data_list = sorted(data, key=lambda x: x.dt)
    print(f"获取到的数据数量: {len(data_list)}")
    
    if len(data_list) > 0:
        print(f"最早数据时间: {data_list[0].dt}")
        print(f"最新数据时间: {data_list[-1].dt}")
