from db_reader import DBSensorDataReader

# 创建数据库读取器实例
reader = DBSensorDataReader()

if reader.connect():
    # 获取最新的一条传感器数据
    latest_data = reader.get_latest_sensordata(1, 1)
    
    if latest_data:
        print(f"数据库中最新信息的时间戳: {latest_data[0]['dt']}")
    else:
        print("数据库中没有找到传感器数据")
    
    # 断开数据库连接
    reader.disconnect()
else:
    print("无法连接到数据库")
