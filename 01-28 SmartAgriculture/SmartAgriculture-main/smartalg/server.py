#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户系统 - API实现
文档路径：doc/user_system.md
所属部分：后端实现
功能：实现用户注册、登录、登出、获取信息和修改权限等API
"""

from flask import request, jsonify, session
# from flask_sockets import Sockets
from gevent import pywsgi
from geventwebsocket.handler import WebSocketHandler
from werkzeug.security import generate_password_hash, check_password_hash

# 首先导入flask_models，确保app实例被完全初始化
from flask_models import app, db, User

from greenhouse import *
from sensor import *
from farm_product import *
from product_cycle import *
from sensor_data import *
# from upload import *  # 暂时注释掉，避免YOLO模型依赖问题

import time
import json
import secrets

LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 54311



# 设置app的secret_key用于session管理
app.config['SECRET_KEY'] = secrets.token_hex(16)
# socketio = SocketIO(app)

# sockets = Sockets(app)



# @sockets.route('/api/sensordata')
# def sensordata_socket(ws):
#     message = ws.receive()
#     msg_json = json.loads(message)
#     greenhouse_id = msg_json["greenhouse_id"]
#     # 是否包含开始时间的检查，判断是获取实时数据还是历史数据
#     if msg_json.__contains__("start_date"):
#         # 历史数据的部分日期为  年月日时分秒
#         sd = msg_json["start_date"]
#         ed = msg_json["end_date"]

#         history = get_history_sensordata(greenhouse_id, sd, ed)
#         ws.send(json.dumps(history))

#     else:
#         # 实时数据的部分
#         while not ws.closed:
#             # message = ws.receive()
#             # print(message)
#             n = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#             x = random_generate_data()

#             sd = SensorData(greenhouse_id=greenhouse_id,
#                             carbon_dioxide=x['carbon_dioxide'],
#                             air_temperature=x['air_temperature'],
#                             air_moisture=x['air_moisture'],
#                             light_intensity=x['light_intensity'],
#                             soil_temperature=x['soil_temperature'],
#                             soil_moisture=x['soil_moisture']
#                             )

#             db.session.add(sd)
#             db.session.commit()

#             d = {"sensor_data": x, "ts": n, "greenhouse_id": greenhouse_id}
#             print(d)
#             ws.send(json.dumps(d))
#             time.sleep(1)





# 用户注册
@app.route('/admin/register', methods=['POST'])
def register():
    # 添加调试信息
    print("收到注册请求")
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # 添加调试信息
    print(f"注册请求参数：username={username}, password={password}")
    
    if not username or not password:
        # 添加调试信息
        print("注册失败：用户名或密码为空")
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    # 检查用户名是否已存在
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        # 添加调试信息
        print(f"注册失败：用户名{username}已存在")
        return jsonify({'code': 400, 'message': '用户名已存在'})
    
    # 创建新用户
    hashed_password = generate_password_hash(password)
    new_user = User(
        username=username,
        password=hashed_password,
        permission_level=1,  # 默认普通用户
        status=0  # 默认待审核
    )
    
    # 添加调试信息
    print(f"创建新用户：{new_user.to_dict()}")
    
    db.session.add(new_user)
    db.session.commit()
    
    # 添加调试信息
    print(f"用户{username}注册成功，状态：待审核")
    
    return jsonify({'code': 200, 'message': '注册成功，请等待管理员审核'})

# 用户登录
@app.route('/admin/login', methods=['POST'])
def login():
    # 添加调试信息
    print("收到登录请求")
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # 添加调试信息
    print(f"登录请求参数：username={username}")
    
    if not username or not password:
        # 添加调试信息
        print("登录失败：用户名或密码为空")
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    # 查找用户
    user = User.query.filter_by(username=username).first()
    
    # 添加调试信息
    if not user:
        print(f"登录失败：用户{username}不存在")
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    # 添加调试信息
    print(f"找到用户：{user.to_dict()}")
    
    # 检查用户状态
    if user.status != 1:
        # 添加调试信息
        print(f"登录失败：用户{username}状态为{user.status}，无法登录")
        return jsonify({'code': 401, 'message': '用户未通过审核或已被拒绝'})
    
    if not check_password_hash(user.password, password):
        # 添加调试信息
        print(f"登录失败：用户{username}密码错误")
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    # 生成token并存储到session
    token = secrets.token_hex(32)
    session['token'] = token
    session['user_id'] = user.id
    
    # 添加调试信息
    print(f"用户{username}登录成功，token：{token}")
    
    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {
            'tokenValue': token
        }
    })

# 用户登出
@app.route('/admin/logout', methods=['POST'])
def logout():
    # 添加调试信息
    print("收到登出请求")
    
    # 清除session
    session.clear()
    
    # 添加调试信息
    print("登出成功")
    
    return jsonify({'code': 200, 'message': '登出成功'})

# 审核通过用户
@app.route('/admin/approve-user', methods=['PUT'])
def approve_user():
    # 添加调试信息
    print("收到审核通过用户请求")
    
    data = request.get_json()
    user_id = data.get('id')
    
    # 添加调试信息
    print(f"审核通过请求参数：user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
        print("审核通过失败：用户ID为空")
        return jsonify({'code': 400, 'message': '用户ID不能为空'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
        print(f"审核通过失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 更新用户状态
    user.status = 1
    db.session.commit()
    
    # 添加调试信息
    print(f"用户{user.username}审核通过")
    
    return jsonify({'code': 200, 'message': '审核通过'})

# 拒绝用户注册
@app.route('/admin/reject-user', methods=['PUT'])
def reject_user():
    # 添加调试信息
    print("收到拒绝用户请求")
    
    data = request.get_json()
    user_id = data.get('id')
    
    # 添加调试信息
    print(f"拒绝用户请求参数：user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
        print("拒绝用户失败：用户ID为空")
        return jsonify({'code': 400, 'message': '用户ID不能为空'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
        print(f"拒绝用户失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 更新用户状态
    user.status = 2
    db.session.commit()
    
    # 添加调试信息
    print(f"用户{user.username}被拒绝")
    
    return jsonify({'code': 200, 'message': '拒绝成功'})

# 获取用户列表
@app.route('/admin/list', methods=['GET'])
def get_user_list():
    # 添加调试信息
    print("收到获取用户列表请求")
    
    # 从session获取用户id
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以访问用户列表'})
    
    # 获取查询参数
    username = request.args.get('username')
    page_num = int(request.args.get('pageNum', 1))
    page_size = int(request.args.get('pageSize', 5))
    
    # 添加调试信息
    print(f"获取用户列表参数：username={username}, page_num={page_num}, page_size={page_size}")
    
    # 查询用户
    query = User.query
    if username:
        query = query.filter(User.username.like(f'%{username}%'))
    
    # 分页查询
    pagination = query.paginate(page=page_num, per_page=page_size)
    users = pagination.items
    total = pagination.total
    
    # 转换为字典
    user_list = [user.to_dict() for user in users]
    
    # 添加调试信息
    print(f"查询到用户列表：共{total}条，当前页{page_num}，每页{page_size}条")
    print(f"用户列表：{user_list}")
    
    return jsonify({
        'code': 200,
        'message': '获取用户列表成功',
        'data': {
            'records': user_list,
            'total': total
        }
    })

# 获取用户信息
@app.route('/admin/info', methods=['GET'])
def get_user_info():
    # 添加调试信息
    print("收到获取用户信息请求")
    
    # 从session获取用户id
    user_id = session.get('user_id')
    
    # 添加调试信息
    print(f"获取用户信息，user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
        print("获取用户信息失败：未登录")
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
        print(f"获取用户信息失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 添加调试信息
    print(f"获取用户信息成功：{user.to_dict()}")
    
    return jsonify({
        'code': 200,
        'message': '获取用户信息成功',
        'data': {
            'username': user.username,
            'permission_level': user.permission_level,
            'status': user.status,
            'auth': [str(user.permission_level)]  # 兼容现有前端代码
        }
    })

# 修改用户权限
@app.route('/admin/update-permission', methods=['PUT'])
def update_permission():
    # 从session获取当前用户id
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以修改权限'})
    
    data = request.get_json()
    user_id = data.get('id')
    permission_level = data.get('permission_level')
    
    if not user_id or not permission_level:
        return jsonify({'code': 400, 'message': '用户id和权限级别不能为空'})
    
    # 检查权限级别是否合法
    if permission_level not in [1, 2]:
        return jsonify({'code': 400, 'message': '权限级别只能是1或2'})
    
    # 查找要修改的用户
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 修改权限
    user.permission_level = permission_level
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '权限修改成功'})

# 删除用户
@app.route('/admin/delete/<int:id>', methods=['DELETE'])
def delete_user(id):
    # 添加调试信息
    print(f"收到删除用户请求，用户ID：{id}")
    
    # 从session获取当前用户id
    current_user_id = session.get('user_id')
    if not current_user_id:
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 检查当前用户是否为管理员
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.permission_level != 2:
        return jsonify({'code': 403, 'message': '只有管理员可以删除用户'})
    
    # 查找要删除的用户
    user = User.query.get(id)
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 不允许删除默认管理员
    if user.username == 'admin':
        return jsonify({'code': 403, 'message': '不允许删除默认管理员'})
    
    # 删除用户
    db.session.delete(user)
    db.session.commit()
    
    # 添加调试信息
    print(f"用户删除成功，用户ID：{id}")
    
    return jsonify({'code': 200, 'message': '用户删除成功'})

@app.route('/api')
def hello_world():
    return 'Hello World!'

@app.route('/api/test', methods=['POST'])
def test_route():
    """简单的测试路由，用于验证服务器是否能正常处理POST请求"""
    print("\n" + "="*50)
    print("====== 测试路由请求到达 ======")
    print("="*50)
    print(f"请求方法: {request.method}")
    print(f"请求URL: {request.url}")
    print(f"请求头: {request.headers}")
    print(f"请求体: {request.data}")
    print(f"Content-Type: {request.headers.get('Content-Type')}")
    
    result = {
        "code": 200,
        "message": "测试路由请求成功",
        "data": {
            "request_method": request.method,
            "content_type": request.headers.get('Content-Type'),
            "request_body": request.data.decode('utf-8') if request.data else ""
        }
    }
    return jsonify(result)


if __name__ == '__main__':
    activate_job()

    app.run(host=LISTEN_HOST, port=LISTEN_PORT, debug=False)

    # server = pywsgi.WSGIServer(
    #     (LISTEN_HOST, LISTEN_PORT), app, handler_class=WebSocketHandler)
    # print("serving flask socket at {}:{}".format(LISTEN_HOST, LISTEN_PORT))
    # server.serve_forever()
