from flask import request, jsonify, session
from flask_models import app, db, SensorData
from smutils import success_result, get_history_sensordata, convert_orm_to_showing_sensor_data, random_generate_data
from final_gru_predictor import final_predictor
import threading
import time
import random
# from websocket import create_connection
import json
import http.client
import urllib.parse
import numpy as np
from datetime import timedelta

# 连接地址是：ws://60.204.149.135/ws/socketServer/1/homework
# 其中1是userId可以随便写，homework是groupid

CURRENT_GREENHOUSE_ID = None

# ws_url = "ws://127.0.0.1:5431/api/sensordata"
ws_url = "http://60.204.149.135/ws/sendAll"
ws_host = "60.204.149.135"


# return_msg = {
#         "chat1":{
#             "columns": ['日期', '空气温度'],
#             "rows": [
#                 { '日期': '1/1', '空气温度': 1393 },
#                 { '日期': '1/2', '空气温度': 3530 },
#                 { '日期': '1/3', '空气温度': 2923 },
#                 { '日期': '1/4', '空气温度': 1723 },
#                 { '日期': '1/5', '空气温度': 3792 },
#                 { '日期': '1/6', '空气温度': 4593 }
#             ]
#         },

#         "chat2" : {
#             "columns": ['日期', '空气湿度'],
#             "rows": [
#                 { '日期': '1/1', '空气湿度': 1393 },
#                 { '日期': '1/2', '空气湿度': 3530 },
#                 { '日期': '1/3', '空气湿度': 2923 },
#                 { '日期': '1/4', '空气湿度': 1723 },
#                 { '日期': '1/5', '空气湿度': 3792 },
#                 { '日期': '1/6', '空气湿度': 4593 }
#             ]
#         },
#         "chat3" : {
#             "columns": ['日期', '二氧化碳浓度'],
#             "rows": [
#                 { '日期': '1/1', '二氧化碳浓度': 1393 },
#                 { '日期': '1/2', '二氧化碳浓度': 3530 },
#                 { '日期': '1/3', '二氧化碳浓度': 2923 },
#                 { '日期': '1/4', '二氧化碳浓度': 1723 },
#                 { '日期': '1/5', '二氧化碳浓度': 3792 },
#                 { '日期': '1/6', '二氧化碳浓度': 4593 }
#             ]
#         },
#         "chat4" : {
#             "columns": ['日期', '光照度'],
#             "rows": [
#                 { '日期': '1/1', '光照度': 1393 },
#                 { '日期': '1/2', '光照度': 3530 },
#                 { '日期': '1/3', '光照度': 2923 },
#                 { '日期': '1/4', '光照度': 1723 },
#                 { '日期': '1/5', '光照度': 3792 },
#                 { '日期': '1/6', '光照度': 4593 }
#             ]
#         },
#         "chat5" : {
#             "columns": ['日期', '土壤温度'],
#             "rows": [
#                 { '日期': '1/1', '土壤温度': 1393 },
#                 { '日期': '1/2', '土壤温度': 3530 },
#                 { '日期': '1/3', '土壤温度': 2923 },
#                 { '日期': '1/4', '土壤温度': 1723 },
#                 { '日期': '1/5', '土壤温度': 3792 },
#                 { '日期': '1/6', '土壤温度': 4593 }
#             ]
#         },
#         "chat6" : {
#             "columns": ['日期', '土壤湿度'],
#             "rows": [
#                 { '日期': '1/1', '土壤湿度': 1393 },
#                 { '日期': '1/2', '土壤湿度': 3530 },
#                 { '日期': '1/3', '土壤湿度': 2923 },
#                 { '日期': '1/4', '土壤湿度': 1723 },
#                 { '日期': '1/5', '土壤湿度': 3792 },
#                 { '日期': '1/6', '土壤湿度': 4593 }
#             ]
#         }
#     }

def gen_data(greenhouse_id):
    from datetime import datetime, timedelta
    # 获取当前时间
    now = datetime.now()
    # 确保时间戳是整10分钟
    adjusted_now = now - timedelta(minutes=now.minute % 10, seconds=now.second, microseconds=now.microsecond)
    
    # 生成传感器数据 - 传递当前时间点，确保数据与时间对应，与数据库生成逻辑一致
    x = random_generate_data(dt=adjusted_now)

    sd = SensorData(greenhouse_id=greenhouse_id,
                    carbon_dioxide=x['carbon_dioxide'],
                    air_temperature=x['air_temperature'],
                    air_moisture=x['air_moisture'],
                    light_intensity=x['light_intensity'],
                    soil_temperature=x['soil_temperature'],
                    soil_moisture=x['soil_moisture'],
                    dt=adjusted_now  # 使用调整后的时间作为数据时间戳
                    )

    db.session.add(sd)
    db.session.commit()
    
    # 添加调试信息：显示新生成的数据
    print(f"\n=== 新生成的数据库数据 ===")
    print(f"时间={adjusted_now}, 空气温度={x['air_temperature']}, 空气湿度={x['air_moisture']}, CO2={x['carbon_dioxide']}, 光照度={x['light_intensity']}, 土壤温度={x['soil_temperature']}, 土壤湿度={x['soil_moisture']}")

    real = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == greenhouse_id).order_by(SensorData.dt.desc()).limit(20)
    

    sortl = sorted(real, key=lambda r: r.dt)
    l = [x.to_dict() for x in sortl]
    
    # 添加调试信息：显示获取到的历史数据
    print(f"\n=== 获取到的历史数据（最新20条） ===")
    for i, data in enumerate(l):
        print(f"数据{i+1}: 时间={data['dt']}, 空气温度={data['air_temperature']}, 空气湿度={data['air_moisture']}, CO2={data['carbon_dioxide']}, 光照度={data['light_intensity']}, 土壤温度={data['soil_temperature']}, 土壤湿度={data['soil_moisture']}")
    
    return l


# @app.before_first_request
def advance_database_time(greenhouse_id):
    """
    自动将数据库中最新时间推进到不超过当前时间的最晚时间，按照10分钟的时间步长
    """
    from datetime import datetime, timedelta
    
    # 获取当前时间
    now = datetime.now()
    # 确保当前时间是整10分钟
    adjusted_now = now - timedelta(minutes=now.minute % 10, seconds=now.second, microseconds=now.microsecond)
    
    # 获取数据库中最新的传感器数据时间
    latest_data = db.session.query(SensorData).filter(
        SensorData.greenhouse_id == greenhouse_id
    ).order_by(SensorData.dt.desc()).first()
    
    if not latest_data:
        # 如果没有数据，从当前时间开始生成
        latest_time = adjusted_now
        # print(f"数据库中没有数据，从当前时间 {latest_time} 开始生成")
    else:
        latest_time = latest_data.dt
    
    # 计算需要生成多少个数据点
    time_diff = adjusted_now - latest_time
    total_minutes = int(time_diff.total_seconds() / 60)
    steps = max(0, total_minutes // 10)  # 10分钟间隔
    
    if steps > 0:
        # print(f"需要生成 {steps} 个数据点，将数据库时间从 {latest_time} 推进到 {adjusted_now}")
        
        # 批量生成数据
        current_time = latest_time
        for i in range(steps):
            current_time += timedelta(minutes=10)
            
            # 生成传感器数据 - 传递当前时间点
            x = random_generate_data(dt=current_time)

            sd = SensorData(greenhouse_id=greenhouse_id,
                            carbon_dioxide=x['carbon_dioxide'],
                            air_temperature=x['air_temperature'],
                            air_moisture=x['air_moisture'],
                            light_intensity=x['light_intensity'],
                            soil_temperature=x['soil_temperature'],
                            soil_moisture=x['soil_moisture'],
                            dt=current_time  # 使用调整后的时间作为数据时间戳
                            )

            db.session.add(sd)
        
        db.session.commit()
        # print(f"成功生成 {steps} 个数据点，数据库最新时间已更新为 {current_time}")
    elif latest_time < adjusted_now - timedelta(minutes=10):
        # 如果最新时间与当前时间相差不到10分钟，生成一个数据点
        current_time = adjusted_now
        # print(f"数据库最新时间 {latest_time} 与当前时间 {adjusted_now} 相差不到10分钟，生成一个数据点")
        
        # 生成传感器数据 - 传递当前时间点
        x = random_generate_data(dt=current_time)

        sd = SensorData(greenhouse_id=greenhouse_id,
                        carbon_dioxide=x['carbon_dioxide'],
                        air_temperature=x['air_temperature'],
                        air_moisture=x['air_moisture'],
                        light_intensity=x['light_intensity'],
                        soil_temperature=x['soil_temperature'],
                        soil_moisture=x['soil_moisture'],
                        dt=current_time  # 使用调整后的时间作为数据时间戳
                        )

        db.session.add(sd)
        db.session.commit()
        # print(f"成功生成数据点，数据库最新时间已更新为 {current_time}")
    else:
        # print(f"数据库最新时间 {latest_time} 已经是当前时间 {adjusted_now} 附近，不需要生成数据")
        pass


def activate_job():
    def run_job():
        with app.test_request_context():
            global CURRENT_GREENHOUSE_ID
            # ws = create_connection(ws_url)
            ws = http.client.HTTPConnection(ws_host, timeout=10)
            headers = {"Content-Type": "application/json"}
            # print("获取ws连接状态 : ", ws.connected)
            
            # 初始化时，先将所有大棚的数据库时间推进到当前时间
            # print("\n=== 初始化：推进所有大棚的数据库时间 ===")
            # 获取所有大棚ID
            from flask_models import Greenhouse
            greenhouses = db.session.query(Greenhouse.id).all()
            greenhouse_ids = [g.id for g in greenhouses]
            
            for greenhouse_id in greenhouse_ids:
                advance_database_time(greenhouse_id)
            
            while True:
                sleep_time = random.randrange(1, 10, 1)
                if CURRENT_GREENHOUSE_ID == None:
                    time.sleep(1)
                    continue
                
                # 定期检查并更新数据库时间
                advance_database_time(CURRENT_GREENHOUSE_ID)
                
                # print("执行后台发送传感器数据任务...")
                # print("当前大棚id : {}".format(CURRENT_GREENHOUSE_ID))

                d = gen_data(CURRENT_GREENHOUSE_ID)
                # 对于实时数据，所有数据都是真实数据，传递None或最后一条数据的时间
                # 实时数据默认使用中位滤波
                return_msg = convert_orm_to_showing_sensor_data(d, smooth_method='median')  # 实时数据不需要区分真实和预测
                try:
                    # 详细日志：检查发送前的数据结构
                # print("\n=== WebSocket发送前的数据检查 ===")
                # print(f"数据类型: {type(return_msg)}")
                # print(f"包含的图表: {list(return_msg.keys())}")
                
                # # 检查每个图表的数据
                # for chart_key in return_msg:
                #     chart_data = return_msg[chart_key]
                #     print(f"\n{chart_key}数据:")
                #     print(f"  columns: {chart_data['columns']}")
                #     print(f"  是否包含平滑数据列: {'平滑' in str(chart_data['columns'])}")
                #     
                #     if chart_data['rows'] and len(chart_data['rows']) > 0:
                #         first_row = chart_data['rows'][0]
                #         print(f"  第一条数据: {first_row}")
                #         print(f"  是否包含平滑数据字段: {'平滑' in str(first_row.keys())}")
                    
                    # 获取当前时间并添加到返回数据中
                    from datetime import datetime
                    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    return_msg_with_time = {
                        **return_msg,
                        "current_time": current_time
                    }
                    
                    params = {
                        "fromUserId": "homework",
                        "msg": "\{\"test\"\}",
                        "userIds": [1]
                    }

                    params["msg"] = json.dumps(return_msg_with_time)

                    param_json = json.dumps(params, ensure_ascii=False)
                    # print("\n=== WebSocket发送的消息 ===")
                    # print(param_json[:500] + "..." if len(param_json) > 500 else param_json)
                    
                    ws.request("POST", "/ws/sendMessage",
                               param_json, headers)

                    r1 = ws.getresponse()
                    # This will return entire content.
                    data = r1.read().decode('utf8')
                    # print("WebSocket响应:", data)
                except Exception as e:
                    # print(e)
                    ws = http.client.HTTPConnection(ws_host, timeout=10)

                time.sleep(sleep_time)

    thread = threading.Thread(target=run_job)
    thread.start()


@app.route('/api/sensordata/history', methods=['POST'])
def history_sensordata():
    """处理历史数据请求，当时间范围超过数据库最新时间时，生成预测数据并合并返回"""
    # 直接在函数最开始打印调试信息，确保请求能够到达
    print("\n" + "="*50)
    print("====== 历史数据请求到达 ======")
    print("="*50)
    print(f"请求方法: {request.method}")
    print(f"请求URL: {request.url}")
    print(f"请求头: {request.headers}")
    print(f"请求体: {request.data}")
    print(f"Content-Type: {request.headers.get('Content-Type')}")
    
    # 初始化结果
    result = success_result.copy()
    
    try:
        # 1. 解析请求参数
        print(f"\n步骤1: 解析请求参数")
        
        # 安全检查：确保请求体是JSON格式
        if not request.is_json:
            # 请求体不是JSON格式
            print(f"请求体不是JSON格式，Content-Type: {request.headers.get('Content-Type')}")
            result = {
                "code": 400,
                "message": "请求体必须是JSON格式",
                "data": {}
            }
            return jsonify(result)
        
        request_json = request.get_json()
        print(f"解析到的JSON数据: {request_json}")
        
        # 安全获取请求参数
        greenhouse_id = request_json.get('greenhouse_id')
        sd = request_json.get('start_date')
        ed = request_json.get('end_date')
        # 获取前端传递的预测开关参数，默认为True
        show_predict = request_json.get('show_predict', True)
        # 获取前端传递的平滑算法参数，默认为'bilateral'
        smooth_method = request_json.get('smooth_method', 'bilateral')
        # 获取前端传递的平滑参数，默认为空字典
        smooth_params = request_json.get('smooth_params', {})
        
        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
            # print(f"转换后的greenhouse_id: {greenhouse_id}")
        except (ValueError, TypeError) as e:
            # print(f"greenhouse_id转换失败: {e}")
            result = {
                "code": 400,
                "message": f"greenhouse_id必须是整数类型: {e}",
                "data": {}
            }
            return jsonify(result)
        
        # 检查必要参数是否存在
        if greenhouse_id is None or not sd or not ed:
            # print(f"缺少必要参数: greenhouse_id={greenhouse_id}, start_date={sd}, end_date={ed}")
            result = {
                "code": 400,
                "message": "缺少必要参数: greenhouse_id, start_date, end_date",
                "data": {}
            }
            return jsonify(result)
        
        # 2. 检查大棚内的传感器状态
        print(f"\n步骤2: 检查大棚内的传感器状态")
        from flask_models import Sensor
        # 获取大棚内所有开启的传感器
        enabled_sensors = db.session.query(Sensor).filter(
            Sensor.greenhouse_id == greenhouse_id,
            Sensor.status == 1
        ).all()
        
        print(f"大棚 {greenhouse_id} 内开启的传感器数量: {len(enabled_sensors)}")
        if not enabled_sensors:
            print(f"大棚 {greenhouse_id} 内没有开启的传感器")
            # 如果没有开启的传感器，返回空数据
            result = {
                "code": 200,
                "message": "大棚内没有开启的传感器",
                "data": {}
            }
            return jsonify(result)
        
        # print(f"大棚ID: {greenhouse_id}")
        # print(f"时间范围: {sd} 至 {ed}")
        # print(f"预测开关: {show_predict}")
        # print(f"平滑算法: {smooth_method}")
        # print(f"平滑参数: {smooth_params}")
        
        # 2. 获取当前时间
        print(f"\n步骤2: 获取当前时间")
        from datetime import datetime
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"当前时间: {current_time}")
        
        # 3. 获取数据库中最新数据的时间
        print(f"\n步骤3: 获取数据库中最新数据的时间")
        latest_data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id
        ).order_by(SensorData.dt.desc()).first()
        print(f"查询结果: {latest_data}")
        
        latest_time = None
        if latest_data:
            latest_time = latest_data.dt
            print(f"数据库中最新数据的时间: {latest_time}")
        else:
            print("数据库中没有找到数据")
            pass
        
        # 4. 转换请求的时间范围为datetime对象
        print(f"\n步骤4: 转换请求的时间范围为datetime对象")
        print(f"转换前 start_date: {sd}")
        print(f"转换前 end_date: {ed}")
        start_date = datetime.strptime(sd, '%Y-%m-%d %H:%M')
        end_date = datetime.strptime(ed, '%Y-%m-%d %H:%M')
        print(f"转换后 start_date: {start_date}")
        print(f"转换后 end_date: {end_date}")
        
        # 5. 检查数据库中最新数据的时间是否早于当前选中的时间范围
        print(f"\n步骤5: 检查是否需要预测")
        need_prediction = False
        prediction_start_time = None
        
        print(f"show_predict={show_predict}, latest_data={latest_data is not None}, latest_time={latest_time is not None}, end_date={end_date is not None}")
        if latest_time and end_date:
            print(f"latest_time={latest_time}, end_date={end_date}")
            print(f"latest_time类型: {type(latest_time)}, end_date类型: {type(end_date)}")
            print(f"latest_time < end_date: {latest_time < end_date}")
        
        # 安全地检查是否需要预测
        if show_predict and latest_data and latest_time and end_date:
            if latest_time < end_date:
                need_prediction = True
                prediction_start_time = latest_time
                print(f"需要预测，预测开始时间: {prediction_start_time}")
            else:
                print(f"不需要预测，最新时间 {latest_time} 不小于结束时间 {end_date}")
        else:
            print(f"不需要预测，条件不满足: show_predict={show_predict}, latest_data={latest_data is not None}, latest_time={latest_time is not None}, end_date={end_date is not None}")
        
        # 6. 获取指定时间范围内的历史数据
        print(f"\n步骤6: 获取指定时间范围内的历史数据")
        print(f"调用get_history_sensordata({greenhouse_id}, {sd}, {ed})")
        history = get_history_sensordata(greenhouse_id, sd, ed)
        print(f"获取到的历史数据数量: {len(history)}")
        
        # 添加调试信息：显示每一条获取到的数据库数据的时间与数值
        if history:
            print("\n=== 数据库数据详情 ===")
            for i, data in enumerate(history[:5]):  # 只显示前5条数据，避免输出过多
                print(f"数据{i+1}: 时间={data['dt']}, 空气温度={data['air_temperature']}, 空气湿度={data['air_moisture']}, CO2={data['carbon_dioxide']}, 光照度={data['light_intensity']}, 土壤温度={data['soil_temperature']}, 土壤湿度={data['soil_moisture']}")
            if len(history) > 5:
                print(f"... 共 {len(history)} 条数据")
        else:
            print("\n=== 数据库数据详情 ===")
            print("没有获取到历史数据")
        
        # 7. 如果需要预测，生成预测数据并合并
        if need_prediction and latest_data and latest_time:
            print(f"\n=== 步骤7: 调用预测模型 ===")
            print(f"使用的平滑算法: {smooth_method}")
            
            try:
                # 1. 获取模型信息和支持的特征
                model_info = final_predictor.get_model_info()
                supported_features = final_predictor.get_supported_features()
                required_features = final_predictor.get_required_features()
                
                print(f"模型信息: {model_info}")
                print(f"支持的特征: {supported_features}")
                print(f"需要的特征: {required_features}")
                
                # 2. 使用预测模型预测未来数据
                print(f"调用final_predictor.predict({greenhouse_id}, {latest_time.strftime('%Y-%m-%d %H:%M:%S')}, {end_date.strftime('%Y-%m-%d %H:%M')}, {smooth_method}, {smooth_params})")
                pred_result = final_predictor.predict(
                    greenhouse_id,
                    last_timestamp=latest_time.strftime('%Y-%m-%d %H:%M:%S'),
                    target_time=end_date.strftime('%Y-%m-%d %H:%M'),
                    smooth_method=smooth_method,
                    smooth_params=smooth_params
                )
                
                if pred_result is not None:
                    print(f"生成的预测数据数量: {len(pred_result)}")
                    print(f"前3条预测数据:")
                    for i in range(min(3, len(pred_result))):
                        print(f"  预测数据{i+1}: {pred_result[i]}")
                    # 将预测数据合并到历史数据中
                    history.extend(pred_result)
                    # 按时间排序
                    history.sort(key=lambda x: x['dt'])
                    print(f"合并后的数据数量: {len(history)}")
                    print(f"合并后的数据字段检查:")
                    for i in range(len(history)):
                        required_fields = ['dt', 'air_temperature', 'air_moisture', 'light_intensity', 'carbon_dioxide', 'soil_temperature', 'soil_moisture']
                        missing_fields = [field for field in required_fields if field not in history[i]]
                        if missing_fields:
                            print(f"  数据{i+1}缺少字段: {missing_fields}")
                else:
                    print("预测模型返回None，无法生成预测数据")
            except Exception as e:
                print(f"预测模型调用失败: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # 8. 转换为前端需要的格式
        # print(f"\n步骤8: 转换为前端需要的格式")
        # print(f"调用convert_orm_to_showing_sensor_data({len(history)}, {latest_time}, {smooth_method}, {smooth_params}, {greenhouse_id})")
        ret_data = convert_orm_to_showing_sensor_data(history, latest_time, smooth_method, smooth_params, greenhouse_id)
        
        # 9. 检查历史数据返回结果
        # print("\n步骤9: 检查历史数据返回结果")
        # print(f"包含的图表: {list(ret_data.keys())}")
        # for chart_key, chart_data in ret_data.items():
        #     print(f"\n{chart_key}数据:")
        #     print(f"  列名: {chart_data['columns']}")
        #     print(f"  数据行数: {len(chart_data['rows'])}")
        #     
        #     if chart_data['rows'] and len(chart_data['rows']) > 0:
        #         first_row = chart_data['rows'][0]
        #         print(f"  第一条数据: {first_row}")
        #         print(f"  最后一条数据: {chart_data['rows'][-1]}")
        #     else:
        #         print(f"  没有数据行")
        
        # 10. 构建返回结果
        # print(f"\n步骤10: 构建返回结果")
        result["data"] = ret_data
        result["current_time"] = current_time
        
        # 确保即使没有数据也返回成功
        # print(f"\n=== 最终返回结果 ===")
        # print(f"返回码: {result['code']}")
        # print(f"返回消息: {result['message']}")
        # print(f"数据是否存在: {result['data'] is not None}")
        # print(f"数据类型: {type(result['data'])}")
        # 
        # print(f"\n=== 历史数据请求结束 ===")
        return jsonify(result)
    except Exception as e:
        # 捕获所有异常，返回适当的错误响应
        # print(f"\n=== 历史数据请求异常 ===")
        # print(f"异常类型: {type(e).__name__}")
        # print(f"异常信息: {str(e)}")
        # import traceback
        # traceback.print_exc()
        
        result = {
            "code": 500,
            "message": f"获取历史数据失败: {str(e)}",
            "data": {}
        }
        # print(f"返回异常结果: {json.dumps(result)}")
        return jsonify(result)


@app.route('/api/sensordata/realtime', methods=['POST'])
def realtime_sensordata():
    greenhouse_id = request.json['greenhouse_id']
    # 获取前端传递的预测开关参数，默认为True
    show_predict = request.json.get('show_predict', True)

    global CURRENT_GREENHOUSE_ID
    CURRENT_GREENHOUSE_ID = greenhouse_id
    result = success_result.copy()
    result["message"] = "开始发送实时传感器数据"
    return jsonify(result)


@app.route('/api/sensordata/error', methods=['GET','POST'])
def error_msg():

    ws = http.client.HTTPConnection(ws_host, timeout=10)
    headers = {"Content-Type": "application/json"}

    try:
        params = {
            "fromUserId": "homework",
            "msg": "\{\"test\"\}",
            "userIds": [1]
        }

        return_msg = {
            "type": "error",
            "content": "xxx 传感器超过阈值！！！！"
        }

        params["msg"] = json.dumps(return_msg)

        param_json = json.dumps(params, ensure_ascii=False)
        # print(param_json)
        ws.request("POST", "/ws/sendMessage",
                    param_json, headers)

        r1 = ws.getresponse()
        # This will return entire content.
        data = r1.read().decode('utf8')
        # print(data)
        ws.close()
    except Exception as e:
        print(e)
        ws.close()

    result = success_result.copy()
    result["msg"] = "发送消息成功"
    return jsonify(result)



@app.route('/api/sensordata/warning', methods=['GET','POST'])
def warning_msg():

    ws = http.client.HTTPConnection(ws_host, timeout=10)
    headers = {"Content-Type": "application/json"}

    try:
        params = {
            "fromUserId": "homework",
            "msg": "\{\"test\"\}",
            "userIds": [1]
        }

        return_msg = {
            "type": "warning",
            "content": "xxx 现在在浇水"
        }

        params["msg"] = json.dumps(return_msg)

        param_json = json.dumps(params, ensure_ascii=False)
        print(param_json)
        ws.request("POST", "/ws/sendMessage",
                    param_json, headers)

        r1 = ws.getresponse()
        # This will return entire content.
        data = r1.read().decode('utf8')
        print(data)
        ws.close()
    except Exception as e:
        print(e)
        ws.close()

    result = success_result.copy()
    result["msg"] = "发送消息成功"
    return jsonify(result)


# @app.route('/api/sensordata/realtimehttp', methods=['POST'])
# def http_realtime_sensordata():
#     greenhouse_id = request.json['greenhouse_id']

#     result = success_result.copy()
#     result["msg"] = "开始发送实时传感器数据"
#     return jsonify(result)


@app.route('/api/sensordata/stop', methods=['POST'])
def stop_realtime_sensordata():
    # greenhouse_id = request.json['greenhouse_id']

    global CURRENT_GREENHOUSE_ID
    CURRENT_GREENHOUSE_ID = None
    result = success_result.copy()
    result["message"] = "停止发送实时传感器数据"
    return jsonify(result)


@app.route('/api/sensordata/predict', methods=['POST'])
def predict_sensordata():
    """使用改进的GRU模型预测未来的传感器数据"""
    # 打印请求体，查看前端发送的参数
    # print(f"预测请求体: {request.json}")
    
    greenhouse_id = request.json['greenhouse_id']
    last_timestamp = request.json.get('last_timestamp', None)
    target_time = request.json.get('target_time', None)  # 添加目标时间参数
    # 获取前端传递的平滑算法参数
    smooth_method = request.json.get('smooth_method', None)
    smooth_params = request.json.get('smooth_params', {})
    # 获取前端传递的模型类型参数，默认为0（GRU模型）
    model_type = int(request.json.get('model_type', 0))
    
    result = success_result.copy()
    
    try:
        # 添加日志，查看greenhouse_id和last_timestamp
        # print(f"预测请求 - greenhouse_id: {greenhouse_id}, last_timestamp: {last_timestamp}, target_time: {target_time}, smooth_method: {smooth_method}, smooth_params: {smooth_params}, model_type: {model_type}")
        
        # 1. 获取模型信息和支持的特征
        model_info = final_predictor.get_model_info()
        supported_features = final_predictor.get_supported_features()
        required_features = final_predictor.get_required_features()
        
        # print(f"模型信息: {model_info}")
        # print(f"支持的特征: {supported_features}")
        # print(f"需要的特征: {required_features}")
        
        # 2. 调用最终的预测模型，传递last_timestamp、target_time、smooth_method、smooth_params和model_type参数
        pred_result = final_predictor.predict(greenhouse_id, last_timestamp, target_time, smooth_method, smooth_params, model_type)
        
        if pred_result is None:
            result["code"] = 400
            result["message"] = "历史数据不足，无法进行预测"
            # 添加日志，查看get_historical_data的实际返回值
            with app.app_context():
                data = final_predictor.get_historical_data(greenhouse_id, smooth_method, smooth_params)
                # print(f"get_historical_data返回值: {data}")
                if data is None:
                    # 检查数据数量
                    count = db.session.query(SensorData).filter(SensorData.greenhouse_id == greenhouse_id).count()
                    # print(f"数据库中大棚 {greenhouse_id} 的数据数量: {count}")
        else:
            # 3. 根据模型支持的输出特征过滤预测结果
            result["data"] = pred_result
            result["message"] = "预测成功"
            result["model_info"] = model_info
            result["supported_features"] = supported_features
            # print(f"预测成功，返回 {len(pred_result)} 条数据")
            
    except Exception as e:
        result["status"] = 500
        result["msg"] = f"预测失败: {str(e)}"
        # print(f"预测异常: {str(e)}")
    
    return jsonify(result)


@app.route('/api/sensordata/clear', methods=['POST'])
def clear_sensordata():
    """清除指定时间范围的传感器数据（仅管理员可用）"""
    # 从session获取当前用户id
    from flask_models import User
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以清除传感器数据'})
    
    try:
        # 解析请求参数
        request_json = request.get_json()
        greenhouse_id = request_json.get('greenhouse_id')
        start_date = request_json.get('start_date')
        end_date = request_json.get('end_date')
        
        # 检查必要参数
        if not greenhouse_id or not start_date or not end_date:
            return jsonify({'code': 400, 'message': '缺少必要参数: greenhouse_id, start_date, end_date'})
        
        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'message': 'greenhouse_id必须是整数类型'})
        
        # 转换时间字符串为datetime对象
        from datetime import datetime
        start_datetime = datetime.strptime(start_date, '%Y-%m-%d %H:%M')
        end_datetime = datetime.strptime(end_date, '%Y-%m-%d %H:%M')
        
        # 执行删除操作
        deleted_count = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= start_datetime,
            SensorData.dt <= end_datetime
        ).delete(synchronize_session=False)
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': f'成功清除 {deleted_count} 条传感器数据',
            'data': {'deleted_count': deleted_count}
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': f'清除数据失败: {str(e)}'})


@app.route('/api/sensordata/move/preview', methods=['POST'])
def preview_move_sensordata():
    """预览平移历史数据的效果（仅管理员可用）"""
    # 从session获取当前用户id
    from flask_models import User
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以平移传感器数据'})
    
    try:
        # 解析请求参数
        request_json = request.get_json()
        greenhouse_id = request_json.get('greenhouse_id')
        source_start_date = request_json.get('source_start_date')
        source_end_date = request_json.get('source_end_date')
        target_start_date = request_json.get('target_start_date')
        target_end_date = request_json.get('target_end_date')
        
        # 检查必要参数
        if not greenhouse_id or not source_start_date or not source_end_date or not target_start_date or not target_end_date:
            return jsonify({'code': 400, 'message': '缺少必要参数: greenhouse_id, source_start_date, source_end_date, target_start_date, target_end_date'})
        
        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'message': 'greenhouse_id必须是整数类型'})
        
        # 转换时间字符串为datetime对象
        from datetime import datetime
        source_start = datetime.strptime(source_start_date, '%Y-%m-%d %H:%M')
        source_end = datetime.strptime(source_end_date, '%Y-%m-%d %H:%M')
        target_start = datetime.strptime(target_start_date, '%Y-%m-%d %H:%M')
        target_end = datetime.strptime(target_end_date, '%Y-%m-%d %H:%M')
        
        # 计算时间偏移量
        time_offset = target_start - source_start
        
        # 获取源时间范围内的数据
        source_data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= source_start,
            SensorData.dt <= source_end
        ).all()
        
        # 获取目标时间范围内的数据（用于显示更改前的数据）
        target_data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= target_start,
            SensorData.dt <= target_end
        ).all()
        
        # 计算显式范围
        all_dates = []
        for data in source_data + target_data:
            all_dates.append(data.dt)
        if all_dates:
            min_date = min(all_dates)
            max_date = max(all_dates)
            time_range = max_date - min_date
            extend_range = time_range * 0.2
            explicit_start = min_date - extend_range
            explicit_end = max_date + extend_range
        else:
            explicit_start = source_start
            explicit_end = target_end
        
        # 获取显式范围内的所有数据
        explicit_data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= explicit_start,
            SensorData.dt <= explicit_end
        ).all()
        
        # 构建预览图表数据
        from smutils import convert_orm_to_showing_sensor_data
        preview_data = []
        for data in explicit_data:
            preview_data.append(data.to_dict())
        
        # 构建更改后的数据（平移后的数据）
        moved_data = []
        for data in preview_data:
            dt = datetime.strptime(data['dt'], '%Y-%m-%d %H:%M:%S')
            # 如果数据在源范围内，平移它
            if source_start <= dt <= source_end:
                new_dt = dt + time_offset
                moved_item = data.copy()
                moved_item['dt'] = new_dt.strftime('%Y-%m-%d %H:%M:%S')
                moved_data.append(moved_item)
            # 如果数据不在目标范围内，保留它
            elif not (target_start <= dt <= target_end):
                moved_data.append(data)
        
        # 转换为图表格式
        charts_before = convert_orm_to_showing_sensor_data(preview_data, None, 'bilateral', {})
        charts_after = convert_orm_to_showing_sensor_data(moved_data, None, 'bilateral', {})
        
        # 合并图表数据（显示更改前和更改后的数据）
        merged_charts = {}
        for key in charts_before:
            if key in charts_after:
                merged_charts[key] = {
                    'columns': ['日期', '更改前', '更改后'],
                    'rows': []
                }
                # 构建日期到值的映射
                before_map = {row['日期']: row[charts_before[key]['columns'][1]] for row in charts_before[key]['rows']}
                after_map = {row['日期']: row[charts_after[key]['columns'][1]] for row in charts_after[key]['rows']}
                
                # 合并所有日期
                all_dates = sorted(list(set(before_map.keys()) | set(after_map.keys())))
                for date in all_dates:
                    merged_charts[key]['rows'].append({
                        '日期': date,
                        '更改前': before_map.get(date, None),
                        '更改后': after_map.get(date, None)
                    })
        
        return jsonify({
            'code': 200,
            'message': '预览生成成功',
            'data': {
                'source_count': len(source_data),
                'target_count': len(target_data),
                'explicit_range': {
                    'start': explicit_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'end': explicit_end.strftime('%Y-%m-%d %H:%M:%S')
                },
                'charts': merged_charts
            }
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'code': 500, 'message': f'预览生成失败: {str(e)}'})


@app.route('/api/sensordata/move/execute', methods=['POST'])
def execute_move_sensordata():
    """执行平移历史数据操作（仅管理员可用）"""
    # 从session获取当前用户id
    from flask_models import User
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以平移传感器数据'})
    
    try:
        # 解析请求参数
        request_json = request.get_json()
        greenhouse_id = request_json.get('greenhouse_id')
        source_start_date = request_json.get('source_start_date')
        source_end_date = request_json.get('source_end_date')
        target_start_date = request_json.get('target_start_date')
        target_end_date = request_json.get('target_end_date')
        
        # 检查必要参数
        if not greenhouse_id or not source_start_date or not source_end_date or not target_start_date or not target_end_date:
            return jsonify({'code': 400, 'message': '缺少必要参数: greenhouse_id, source_start_date, source_end_date, target_start_date, target_end_date'})
        
        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
        except (ValueError, TypeError):
            return jsonify({'code': 400, 'message': 'greenhouse_id必须是整数类型'})
        
        # 转换时间字符串为datetime对象
        from datetime import datetime
        source_start = datetime.strptime(source_start_date, '%Y-%m-%d %H:%M')
        source_end = datetime.strptime(source_end_date, '%Y-%m-%d %H:%M')
        target_start = datetime.strptime(target_start_date, '%Y-%m-%d %H:%M')
        target_end = datetime.strptime(target_end_date, '%Y-%m-%d %H:%M')
        
        # 计算时间偏移量
        time_offset = target_start - source_start
        
        # 获取源时间范围内的数据
        source_data = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= source_start,
            SensorData.dt <= source_end
        ).all()
        
        # 删除目标时间范围内的现有数据
        deleted_count = db.session.query(SensorData).filter(
            SensorData.greenhouse_id == greenhouse_id,
            SensorData.dt >= target_start,
            SensorData.dt <= target_end
        ).delete(synchronize_session=False)
        
        # 创建平移后的数据
        moved_count = 0
        for data in source_data:
            # 创建新的数据记录，修改时间戳
            new_data = SensorData(
                greenhouse_id=data.greenhouse_id,
                carbon_dioxide=data.carbon_dioxide,
                air_temperature=data.air_temperature,
                air_moisture=data.air_moisture,
                light_intensity=data.light_intensity,
                soil_temperature=data.soil_temperature,
                soil_moisture=data.soil_moisture,
                dt=data.dt + time_offset
            )
            db.session.add(new_data)
            moved_count += 1
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': f'成功平移 {moved_count} 条传感器数据，覆盖了 {deleted_count} 条现有数据',
            'data': {
                'moved_count': moved_count,
                'deleted_count': deleted_count
            }
        })
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'code': 500, 'message': f'执行平移失败: {str(e)}'})
