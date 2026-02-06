from flask_models import *
from smutils import random_generate_data
import random
import datetime

# 生成测试数据的脚本

def generate_test_data():
    with app.app_context():
        # 1. 创建温室数据
        print("正在创建温室数据...")
        greenhouse_names = ["温室A", "温室B", "温室C", "温室D"]
        greenhouses = []
        
        for name in greenhouse_names:
            greenhouse = Greenhouse(name=name)
            db.session.add(greenhouse)
            greenhouses.append(greenhouse)
        db.session.commit()
        
        # 2. 创建传感器数据
        print("正在创建传感器数据...")
        sensor_types = ["空气温度传感器", "空气湿度传感器", "土壤温度传感器", "土壤湿度传感器", "光照传感器", "二氧化碳浓度传感器"]
        
        for greenhouse in greenhouses:
            for sensor_type in sensor_types:
                # 每个温室每种类型的传感器创建1个
                sensor = Sensor(
                    name=f"{greenhouse.name}-{sensor_type}",
                    sensor_type=sensor_type,
                    position=f"{greenhouse.name}内",
                    greenhouse_id=greenhouse.id,
                    alert_threshold="80"
                )
                db.session.add(sensor)
        db.session.commit()
        
        # 3. 生成传感器数据
        print("正在生成传感器数据...")
        # 为每个温室生成最近24小时的传感器数据，每小时1条
        now = datetime.datetime.now()
        
        for greenhouse in greenhouses:
            for i in range(24):  # 过去24小时
                # 生成时间
                dt = now - datetime.timedelta(hours=i)
                
                # 使用现有函数生成随机传感器数据
                sensor_data = random_generate_data()
                
                # 创建传感器数据记录
                sd = SensorData(
                    greenhouse_id=greenhouse.id,
                    carbon_dioxide=sensor_data['carbon_dioxide'],
                    air_temperature=sensor_data['air_temperature'],
                    air_moisture=sensor_data['air_moisture'],
                    light_intensity=sensor_data['light_intensity'],
                    soil_temperature=sensor_data['soil_temperature'],
                    soil_moisture=sensor_data['soil_moisture'],
                    dt=dt
                )
                db.session.add(sd)
        db.session.commit()
        
        # 4. 创建农场产品数据
        print("正在创建农场产品数据...")
        farm_products = [
            {"name": "番茄", "greenhouse_id": greenhouses[0].id},
            {"name": "黄瓜", "greenhouse_id": greenhouses[1].id},
            {"name": "草莓", "greenhouse_id": greenhouses[2].id},
            {"name": "生菜", "greenhouse_id": greenhouses[3].id}
        ]
        
        for product in farm_products:
            fp = FarmProduct(
                name=product["name"],
                greenhouse_id=product["greenhouse_id"]
            )
            db.session.add(fp)
        db.session.commit()
        
        # 5. 创建生产周期数据
        print("正在创建生产周期数据...")
        farm_products = FarmProduct.query.all()
        
        for product in farm_products:
            pc = ProductCycle(
                farmproduct_id=product.id,
                cycle_name="生长阶段",
                date=datetime.datetime.now().date()
            )
            db.session.add(pc)
        db.session.commit()
        
        print("测试数据生成完成！")
        print(f"生成了 {len(greenhouses)} 个温室")
        print(f"生成了 {Sensor.query.count()} 个传感器")
        print(f"生成了 {SensorData.query.count()} 条传感器数据")
        print(f"生成了 {FarmProduct.query.count()} 种农场产品")
        print(f"生成了 {ProductCycle.query.count()} 个生产周期")

if __name__ == "__main__":
    generate_test_data()
