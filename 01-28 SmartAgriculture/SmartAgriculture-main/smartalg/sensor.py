from flask import request, jsonify
from flask_models import *
from smutils import *


def list_s(all_sensors=None):
    if all_sensors == None:
        all_sensors = Sensor.query.all()

    data = []
    for sensor in all_sensors:
        d = sensor.to_dict()
        d['greenhouse_name'] = sensor.greenhouse.name
        data.append(d)
    return data

@app.route('/sensor/listtype', methods=['GET','POST'])
def list_sensor_type():
    data = [
        "空气温度传感器",
        "空气湿度传感器",
        "土壤温度传感器",
        "土壤湿度传感器",
        "光照传感器",
        "二氧化碳浓度传感器"
    ]
    result = success_result.copy()
    result["data"] = data
    return jsonify(result)

@app.route('/sensor/list', methods=['GET','POST'])
def list_sensor():
    data = []

    if request.data.decode('utf-8') != '' and request.is_json and request.json.__contains__("greenhouse_id"):
        greenhouse_id = request.json['greenhouse_id']
    
        greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
        if greenhouse == None:
            result = notfound_result.copy()
            result['msg'] = "没有找到对应的大棚信息"
            # result['data'] = list_s()
            return jsonify(result)
        
        sensors = Sensor.query.filter_by(greenhouse_id=greenhouse_id).all()

        data = list_s(sensors)
    else:
        data = list_s()

    result = success_result.copy()
    result["data"] = data
    return jsonify(result)


@app.route('/sensor/insert', methods=['POST'])
def insert_sensor():
    try:
        from id_manager import find_min_available_id, is_id_available
        
        # 安全获取请求参数
        sensor_id = request.json.get('id')  # 支持手动指定ID
        name = request.json.get('name')
        sensor_type = request.json.get('sensor_type')
        position = request.json.get('position')
        greenhouse_id = request.json.get('greenhouse_id')
        alert_threshold = request.json.get('alert_threshold')
        status = request.json.get('status', 1)  # 默认开启

        # 检查必要参数是否存在
        if not all([name, sensor_type, position, greenhouse_id, alert_threshold]):
            result = {
                "code": 400,
                "message": "缺少必要参数",
                "data": {
                    "missing": [
                        "name" if not name else "",
                        "sensor_type" if not sensor_type else "",
                        "position" if not position else "",
                        "greenhouse_id" if not greenhouse_id else "",
                        "alert_threshold" if not alert_threshold else ""
                    ]
                }
            }
            return jsonify(result)

        # 确保greenhouse_id是整数类型
        try:
            greenhouse_id = int(greenhouse_id)
        except (ValueError, TypeError):
            result = {
                "code": 400,
                "message": "greenhouse_id必须是整数类型",
                "data": {}
            }
            return jsonify(result)

        # 确保alert_threshold是浮点数类型
        try:
            alert_threshold = float(alert_threshold)
        except (ValueError, TypeError):
            result = {
                "code": 400,
                "message": "alert_threshold必须是数字类型",
                "data": {}
            }
            return jsonify(result)

        # 处理传感器ID
        if sensor_id:
            # 如果手动指定了ID
            try:
                sensor_id = int(sensor_id)
                # 检查ID是否可用
                if not is_id_available(db, Sensor, sensor_id):
                    result = {
                        "code": 400,
                        "message": f"指定的ID {sensor_id} 已被使用",
                        "data": {}
                    }
                    return jsonify(result)
            except (ValueError, TypeError):
                result = {
                    "code": 400,
                    "message": "sensor_id必须是整数类型",
                    "data": {}
                }
                return jsonify(result)
        else:
            # 如果没有指定ID，自动查找最小空位
            sensor_id = find_min_available_id(db, Sensor)

        # 检查大棚是否存在
        greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
        if greenhouse == None:
            result = notfound_result.copy()
            result['msg'] = "没有找到对应的大棚信息"
            return jsonify(result)
        
        # 创建传感器
        sensor = Sensor(
            id=sensor_id,
            name=name,
            sensor_type=sensor_type,
            position=position,
            alert_threshold=alert_threshold,
            greenhouse_id=greenhouse_id,
            status=status
        )
        db.session.add(sensor)
        db.session.commit()

        result = success_result
        result["data"] = {"sensor_id": sensor_id}
        return jsonify(result)
    except Exception as e:
        # 捕获所有异常，返回友好的错误信息
        result = {
            "code": 500,
            "message": f"新增传感器失败: {str(e)}",
            "data": {}
        }
        return jsonify(result)



# 编辑按钮-tested
@app.route('/sensor/update', methods=['POST'])
def update_sensor():

    sensor_id = request.json['id']
    name = request.json['name']
    sensor_type = request.json['sensor_type']
    position = request.json['position']
    greenhouse_id = request.json['greenhouse_id']
    alert_threshold = request.json['alert_threshold']
    status = request.json.get('status', 1)  # 默认开启

    sensor = Sensor.query.filter_by(id=sensor_id).first()
    if sensor == None:
        result = notfound_result.copy()
        result['msg'] = "没有找到对应的传感器信息"
        # result['data'] = list_s()
        return jsonify(result)


    greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
    if greenhouse == None:
        result = notfound_result.copy()
        result['msg'] = "没有找到对应的大棚信息"
        # result['data'] = list_s()
        return jsonify(result)
    
    sensor.name = name
    sensor.sensor_type = sensor_type
    sensor.position = position
    sensor.greenhouse_id = greenhouse_id
    sensor.alert_threshold = alert_threshold
    sensor.status = status
    db.session.commit()

    # data = list_s()

    result = success_result
    # result["data"] = data
    return jsonify(result)




# 删除按钮-tested
@app.route('/sensor/delete', methods=['POST'])
def delete_sensor():
    sensor_id = request.json['id']
    sensor = db.session.query(Sensor).filter(Sensor.id == sensor_id).first()
    
    if sensor == None:
        result = notfound_result.copy()
        result['msg'] = "没有找到对应的传感器信息"
        # result['data'] = list_s()
        return jsonify(result)
    
    db.session.delete(sensor)
    db.session.commit()

    # data = list_s()

    result = success_result
    # result["data"] = data
    return jsonify(result)


# 传感器状态切换API
@app.route('/sensor/toggle-status', methods=['POST'])
def toggle_sensor_status():
    sensor_id = request.json['id']
    sensor = db.session.query(Sensor).filter(Sensor.id == sensor_id).first()
    
    if sensor == None:
        result = notfound_result.copy()
        result['msg'] = "没有找到对应的传感器信息"
        return jsonify(result)
    
    # 确保status是整数类型
    try:
        current_status = int(sensor.status)
    except (ValueError, TypeError):
        # 如果转换失败，默认为0（关闭状态）
        current_status = 0
    
    # 切换状态
    new_status = 1 - current_status
    sensor.status = new_status
    db.session.commit()

    result = success_result
    result['data'] = {
        'sensor_id': sensor_id,
        'new_status': new_status
    }
    return jsonify(result)



# 按位置筛选传感器-tested
@app.route('/sensor/filter', methods=['POST'])
def filter_sensor():
    greenhouse_id = request.json['greenhouse_id']
    
    greenhouse = Greenhouse.query.filter_by(id=greenhouse_id).first()
    if greenhouse == None:
        result = notfound_result.copy()
        result['msg'] = "没有找到对应的大棚信息"
        # result['data'] = list_s()
        return jsonify(result)
    
    sensors = Sensor.query.filter_by(greenhouse_id=greenhouse_id).all()
    
    data = list_s(sensors)
    result = success_result.copy()
    result["data"] = data
    return jsonify(result)