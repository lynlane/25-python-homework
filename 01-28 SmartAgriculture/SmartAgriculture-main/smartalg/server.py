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

import time
import json
import secrets
import requests

# 设置app的secret_key用于session管理
app.config['SECRET_KEY'] = secrets.token_hex(16)

# 然后导入各个模块
from greenhouse import *
from sensor import *
from farm_product import *
from product_cycle import *
from sensor_data import *
# from upload import *  # 暂时注释掉，避免YOLO模型依赖问题

# 导入functioncall处理器
from functioncall.functioncall_handler import FunctionCallHandler

# 创建functioncall处理器实例
functioncall_handler = FunctionCallHandler()

LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 54311


def get_user_permission_level():
    """获取当前用户的权限级别"""
    permission_level = 1  # 默认普通用户权限
    
    try:
        current_user_id = session.get('user_id')
        
        if current_user_id:
            from flask_models import User
            current_user = User.query.get(current_user_id)
            if current_user:
                permission_level = current_user.permission_level
    except RuntimeError:
        # 在请求上下文之外调用时，返回默认权限级别
        pass
    
    return permission_level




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
    # print("收到注册请求")
    
    try:
        from id_manager import find_min_available_id, is_id_available
        
        data = request.get_json()
        user_id = data.get('id')  # 支持手动指定ID
        username = data.get('username')
        password = data.get('password')
        
        # 添加调试信息
        # print(f"注册请求参数：id={user_id}, username={username}, password={password}")
        
        if not username or not password:
            # 添加调试信息
        # print("注册失败：用户名或密码为空")
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
        
        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            # 添加调试信息
        # print(f"注册失败：用户名{username}已存在")
            return jsonify({'code': 400, 'message': '用户名已存在'})
        
        # 处理用户ID
        if user_id:
            # 如果手动指定了ID
            try:
                user_id = int(user_id)
                # 检查ID是否可用
                if not is_id_available(db, User, user_id):
                    return jsonify({'code': 400, 'message': f'指定的用户ID {user_id} 已被使用'})
            except (ValueError, TypeError):
                return jsonify({'code': 400, 'message': '用户ID必须是整数类型'})
        else:
            # 如果没有指定ID，自动查找最小空位
            user_id = find_min_available_id(db, User)
        
        # 创建新用户
        hashed_password = generate_password_hash(password)
        new_user = User(
            id=user_id,
            username=username,
            password=hashed_password,
            permission_level=1,  # 默认普通用户
            status=0  # 默认待审核
        )
        
        # 添加调试信息
        # print(f"创建新用户：{new_user.to_dict()}")
        
        db.session.add(new_user)
        db.session.commit()
        
        # 添加调试信息
        # print(f"用户{username}注册成功，状态：待审核")
        
        return jsonify({'code': 200, 'message': '注册成功，请等待管理员审核', 'data': {'user_id': user_id}})
    except Exception as e:
        return jsonify({'code': 500, 'message': f'注册失败: {str(e)}'})

# 用户登录
@app.route('/admin/login', methods=['POST'])
def login():
    # 添加调试信息
    # print("收到登录请求")
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # 添加调试信息
    # print(f"登录请求参数：username={username}")
    
    if not username or not password:
        # 添加调试信息
    # print("登录失败：用户名或密码为空")
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
    
    # 查找用户
    user = User.query.filter_by(username=username).first()
    
    # 添加调试信息
    if not user:
        # print(f"登录失败：用户{username}不存在")
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    # 添加调试信息
    # print(f"找到用户：{user.to_dict()}")
    
    # 检查用户状态
    if user.status != 1:
        # 添加调试信息
    # print(f"登录失败：用户{username}状态为{user.status}，无法登录")
        return jsonify({'code': 401, 'message': '用户未通过审核或已被拒绝'})
    
    if not check_password_hash(user.password, password):
        # 添加调试信息
    # print(f"登录失败：用户{username}密码错误")
        return jsonify({'code': 401, 'message': '用户名或密码错误'})
    
    # 生成token并存储到session
    token = secrets.token_hex(32)
    session['token'] = token
    session['user_id'] = user.id
    
    # 添加调试信息
    # print(f"用户{username}登录成功，token：{token}")
    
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
    # print("收到登出请求")
    
    # 清除session
    session.clear()
    
    # 添加调试信息
    # print("登出成功")
    
    return jsonify({'code': 200, 'message': '登出成功'})

# 审核通过用户
@app.route('/admin/approve-user', methods=['PUT'])
def approve_user():
    # 添加调试信息
    # print("收到审核通过用户请求")
    
    data = request.get_json()
    user_id = data.get('id')
    
    # 添加调试信息
    # print(f"审核通过请求参数：user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
    # print("审核通过失败：用户ID为空")
        return jsonify({'code': 400, 'message': '用户ID不能为空'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
    # print(f"审核通过失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 更新用户状态
    user.status = 1
    db.session.commit()
    
    # 添加调试信息
    # print(f"用户{user.username}审核通过")
    
    return jsonify({'code': 200, 'message': '审核通过'})

# 拒绝用户注册
@app.route('/admin/reject-user', methods=['PUT'])
def reject_user():
    # 添加调试信息
    # print("收到拒绝用户请求")
    
    data = request.get_json()
    user_id = data.get('id')
    
    # 添加调试信息
    # print(f"拒绝用户请求参数：user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
    # print("拒绝用户失败：用户ID为空")
        return jsonify({'code': 400, 'message': '用户ID不能为空'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
    # print(f"拒绝用户失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 更新用户状态
    user.status = 2
    db.session.commit()
    
    # 添加调试信息
    # print(f"用户{user.username}被拒绝")
    
    return jsonify({'code': 200, 'message': '拒绝成功'})

# 获取用户列表
@app.route('/admin/list', methods=['GET'])
def get_user_list():
    # 添加调试信息
    # print("收到获取用户列表请求")
    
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
    # print(f"获取用户列表参数：username={username}, page_num={page_num}, page_size={page_size}")
    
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
    # print(f"查询到用户列表：共{total}条，当前页{page_num}，每页{page_size}条")
    # print(f"用户列表：{user_list}")
    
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
    # print("收到获取用户信息请求")
    
    # 从session获取用户id
    user_id = session.get('user_id')
    
    # 添加调试信息
    # print(f"获取用户信息，user_id={user_id}")
    
    if not user_id:
        # 添加调试信息
    # print("获取用户信息失败：未登录")
        return jsonify({'code': 401, 'message': '未登录'})
    
    # 查找用户
    user = User.query.get(user_id)
    if not user:
        # 添加调试信息
    # print(f"获取用户信息失败：用户ID{user_id}不存在")
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    # 添加调试信息
    # print(f"获取用户信息成功：{user.to_dict()}")
    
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
    # print(f"收到删除用户请求，用户ID：{id}")
    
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
    # print(f"用户删除成功，用户ID：{id}")
    
    return jsonify({'code': 200, 'message': '用户删除成功'})

@app.route('/api')
def hello_world():
    return 'Hello World!'

@app.route('/api/test', methods=['POST'])
def test_route():
    """简单的测试路由，用于验证服务器是否能正常处理POST请求"""
    # print("\n" + "="*50)
    # print("====== 测试路由请求到达 ======")
    # print("="*50)
    # print(f"请求方法: {request.method}")
    # print(f"请求URL: {request.url}")
    # print(f"请求头: {request.headers}")
    # print(f"请求体: {request.data}")
    # print(f"Content-Type: {request.headers.get('Content-Type')}")
    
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

def call_llm_api_non_stream(message):
    """非流式调用大模型API，返回完整响应"""
    try:
        url = "https://ark.cn-beijing.volces.com/api/v3/responses"
        headers = {
            "Authorization": "Bearer 2cacb8c3-1f8a-4c96-a051-10d8156d55e9",
            "Content-Type": "application/json"
        }
        # 根据用户权限动态生成系统提示词
        permission_level = get_user_permission_level()
        system_prompt = functioncall_handler.generate_functioncall_prompt(permission_level)

        
        data = {
            "model": "doubao-seed-1-8-251228",
            "input": [
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": system_prompt
                        }
                    ]
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": message
                        }
                    ]
                }
            ],
            "stream": False
        }
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()  # 检查响应状态码
        return response.json()
    except Exception as e:
        print(f"调用大模型API失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def call_llm_api_stream(message):
    """流式调用大模型API，返回模型的响应"""
    try:
        url = "https://ark.cn-beijing.volces.com/api/v3/responses"
        headers = {
            "Authorization": "Bearer 2cacb8c3-1f8a-4c96-a051-10d8156d55e9",
            "Content-Type": "application/json"
        }
        # 根据用户权限动态生成系统提示词
        permission_level = get_user_permission_level()
        system_prompt = functioncall_handler.generate_functioncall_prompt(permission_level)
        data = {
            "model": "doubao-seed-1-8-251228",
            "input": [
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": system_prompt
                        }
                    ]
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": message
                        }
                    ]
                }
            ],
            "stream": True
        }
        response = requests.post(url, headers=headers, json=data, timeout=60, stream=True)
        response.raise_for_status()  # 检查响应状态码
        return response
    except Exception as e:
        print(f"调用大模型API失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

@app.route('/chat', methods=['POST'])
def chat():
    """对话接口，接收前端发送的消息和勾选状态，流式调用大模型API返回响应"""
    try:
        # 接收前端发送的数据
        data = request.get_json()
        message = data.get('message', '')
        
        print("=" * 80)
        print("开始处理新的流式响应任务")
        print(f"用户提示词: '{message}'")
        print("=" * 80)
        
        # 调用大模型API获取流式响应
        response = call_llm_api_stream(message)
        
        if not response:
            print("=" * 80)
            print("流式响应任务处理失败")
            print(f"用户提示词: '{message}'")
            print("错误: 调用模型失败")
            print("=" * 80)
            return jsonify({"code": 500, "message": "调用模型失败"})
        
        # 设置响应头，支持SSE
        def generate():
            content = ""
            buffer = b""  # 字节缓冲区，用于处理不完整的UTF-8字符
            print("开始处理流式响应")
            for i, chunk in enumerate(response.iter_content(chunk_size=1024)):
                if chunk:
                    print(f"收到第{i+1}个chunk，大小: {len(chunk)}字节")
                    print(f"chunk内容前50字节: {chunk[:50]}")
                    # 将新chunk添加到缓冲区
                    buffer += chunk
                    print(f"当前缓冲区大小: {len(buffer)}字节")
                    try:
                        # 尝试解码整个缓冲区
                        chunk_str = buffer.decode('utf-8')
                        print(f"解码成功，字符串长度: {len(chunk_str)}")
                        print(f"解码后内容前100字符: {chunk_str[:100]}")
                        # 分割事件
                        events = chunk_str.strip().split('\n\n')
                        print(f"分割出{len(events)}个事件")
                        for j, event in enumerate(events):
                            print(f"处理第{j+1}个事件")
                            print(f"事件内容: {event}")
                            if not event:
                                continue
                            # 检查是否是data字段
                            lines = event.split('\n')
                            print(f"事件包含{len(lines)}行")
                            for line in lines:
                                print(f"处理行: {line}")
                                if line.startswith('data: '):
                                    data_content = line[6:]
                                    print(f"数据内容: {data_content}")
                                    if data_content == '[DONE]':
                                        # 流结束
                                        print(f"流结束，完整消息: {content}")
                                        yield f"data: {json.dumps({'code': 200, 'message': content, 'done': True})}\n\n"
                                        # 输出总结信息
                                        print("=" * 80)
                                        print("流式响应任务处理完成")
                                        print(f"用户提示词: '{message}'")
                                        print(f"大模型回复: '{content}'")
                                        print("=" * 80)
                                        return
                                    try:
                                        # 解析JSON数据
                                        event_data = json.loads(data_content)
                                        print(f"解析后的数据: {json.dumps(event_data, ensure_ascii=False)}")
                                        # 提取文本内容
                                        text = ""
                                        
                                        # 处理不同类型的事件
                                        if "output" in event_data:
                                            print(f"包含output字段，长度: {len(event_data['output'])}")
                                            for item in event_data["output"]:
                                                print(f"处理output项: {json.dumps(item, ensure_ascii=False)}")
                                                if item.get("type") == "message" and item.get("role") == "assistant":
                                                    item_content = item.get("content", [])
                                                    print(f"消息内容长度: {len(item_content)}")
                                                    for content_item in item_content:
                                                        print(f"处理内容项: {json.dumps(content_item, ensure_ascii=False)}")
                                                        if content_item.get("type") == "output_text":
                                                            text = content_item.get("text", "")
                    
                                        # 处理response.content_part.done事件
                                        elif event_data.get("type") == "response.content_part.done":
                                            print("处理response.content_part.done事件")
                                            part = event_data.get("part", {})
                                            if part.get("type") == "output_text":
                                                text = part.get("text", "")
                    
                                        # 处理response.output_item.done事件
                                        elif event_data.get("type") == "response.output_item.done":
                                            print("处理response.output_item.done事件")
                                            item = event_data.get("item", {})
                                            if item.get("type") == "message" and item.get("role") == "assistant":
                                                item_content = item.get("content", [])
                                                for content_item in item_content:
                                                    if content_item.get("type") == "output_text":
                                                        text = content_item.get("text", "")
                    
                                        if text:
                                            print(f"提取的文本: '{text}'")
                                            content += text
                                            print(f"当前累计内容: '{content}'")
                                            # 发送当前内容
                                            yield f"data: {json.dumps({'code': 200, 'message': text, 'done': False})}\n\n"
                                    except json.JSONDecodeError as e:
                                        print(f"解析JSON失败: {e}")
                                        # 忽略解析错误
                                        pass
                            # 清空缓冲区，因为已经处理了所有完整的事件
                            buffer = b""
                            print("清空缓冲区")
                    except UnicodeDecodeError as e:
                        print(f"Unicode解码失败: {e}")
                        print(f"缓冲区末尾10字节: {buffer[-10:]}")
                        # 缓冲区中的数据不是完整的UTF-8字符，保留在缓冲区中
                        # 等待下一个chunk
                        print("保留缓冲区，等待下一个chunk")
                        pass
            # 处理剩余的缓冲区数据
            if buffer:
                print(f"处理剩余缓冲区数据，大小: {len(buffer)}字节")
                try:
                    chunk_str = buffer.decode('utf-8')
                    print(f"剩余数据解码成功: {chunk_str}")
                    # 处理剩余的事件
                    events = chunk_str.strip().split('\n\n')
                    print(f"剩余数据分割出{len(events)}个事件")
                    for event in events:
                        if not event:
                            continue
                        lines = event.split('\n')
                        for line in lines:
                            if line.startswith('data: '):
                                data_content = line[6:]
                                if data_content == '[DONE]':
                                    print(f"流结束，完整消息: {content}")
                                    yield f"data: {json.dumps({'code': 200, 'message': content, 'done': True})}\n\n"
                                    # 输出总结信息
                                    print("=" * 80)
                                    print("流式响应任务处理完成")
                                    print(f"用户提示词: '{message}'")
                                    print(f"大模型回复: '{content}'")
                                    print("=" * 80)
                                    return
                                try:
                                    event_data = json.loads(data_content)
                                    text = ""
                                    
                                    # 处理不同类型的事件
                                    if "output" in event_data:
                                        for item in event_data["output"]:
                                            if item.get("type") == "message" and item.get("role") == "assistant":
                                                item_content = item.get("content", [])
                                                for content_item in item_content:
                                                    if content_item.get("type") == "output_text":
                                                        text = content_item.get("text", "")
                    
                                    # 处理response.content_part.done事件
                                    elif event_data.get("type") == "response.content_part.done":
                                        part = event_data.get("part", {})
                                        if part.get("type") == "output_text":
                                            text = part.get("text", "")
                    
                                    # 处理response.output_item.done事件
                                    elif event_data.get("type") == "response.output_item.done":
                                        item = event_data.get("item", {})
                                        if item.get("type") == "message" and item.get("role") == "assistant":
                                            item_content = item.get("content", [])
                                            for content_item in item_content:
                                                if content_item.get("type") == "output_text":
                                                    text = content_item.get("text", "")
                    
                                    if text:
                                        content += text
                                        yield f"data: {json.dumps({'code': 200, 'message': text, 'done': False})}\n\n"
                                except json.JSONDecodeError:
                                    pass
                except UnicodeDecodeError:
                    print("剩余数据解码失败，忽略")
                    # 忽略最后的不完整字符
                    pass
            print("流式响应处理完成")
            # 输出总结信息
            print("=" * 80)
            print("流式响应任务处理完成")
            print(f"用户提示词: '{message}'")
            print(f"大模型回复: '{content}'")
            print("=" * 80)
        
        return app.response_class(generate(), mimetype='text/event-stream')
    except Exception as e:
        print(f"处理消息时发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        # 处理异常
        return jsonify({"code": 500, "message": f"处理消息时发生错误: {str(e)}"})


# FunctionCall API路由
@app.route('/api/functioncall/functions', methods=['GET'])
def get_functions():
    """获取可用的functioncall列表，根据用户权限过滤"""
    # 从session获取用户权限级别
    current_user_id = session.get('user_id')
    permission_level = 1  # 默认普通用户权限
    
    if current_user_id:
        from flask_models import User
        current_user = User.query.get(current_user_id)
        if current_user:
            permission_level = current_user.permission_level
    
    functions = functioncall_handler.get_available_functions(permission_level)
    return jsonify({
        "code": 200,
        "message": "获取functioncall列表成功",
        "data": functions
    })

@app.route('/api/functioncall/execute', methods=['POST'])
def execute_function():
    """执行functioncall，支持单个或批量调用，检查用户权限"""
    # 从session获取用户权限级别
    current_user_id = session.get('user_id')
    permission_level = 1  # 默认普通用户权限
    
    if current_user_id:
        from flask_models import User
        current_user = User.query.get(current_user_id)
        if current_user:
            permission_level = current_user.permission_level
    
    data = request.get_json()
    
    # 检查是否是批量调用
    function_calls = data.get('functions')
    if function_calls:
        # 批量调用
        if not isinstance(function_calls, list):
            return jsonify({
                "code": 400,
                "message": "functions字段必须是数组"
            })
        
        results = functioncall_handler.execute_functions(function_calls, permission_level)
        return jsonify({
            "code": 200,
            "message": "批量执行完成",
            "data": {
                "results": results,
                "total": len(results),
                "success_count": sum(1 for r in results if r['success']),
                "error_count": sum(1 for r in results if not r['success'])
            }
        })
    else:
        # 单个调用
        function_name = data.get('function')
        arguments = data.get('arguments', {})
        
        if not function_name:
            return jsonify({
                "code": 400,
                "message": "函数名不能为空"
            })
        
        result = functioncall_handler.execute_function(function_name, arguments, permission_level)
        return jsonify({
            "code": 200 if result['success'] else 400,
            "message": "执行成功" if result['success'] else "执行失败",
            "data": result
        })

@app.route('/api/functioncall/prompt', methods=['GET'])
def get_functioncall_prompt():
    """获取动态生成的functioncall提示词，根据用户权限"""
    # 从session获取用户权限级别
    current_user_id = session.get('user_id')
    permission_level = 1  # 默认普通用户权限
    
    if current_user_id:
        from flask_models import User
        current_user = User.query.get(current_user_id)
        if current_user:
            permission_level = current_user.permission_level
    
    prompt = functioncall_handler.generate_functioncall_prompt(permission_level)
    return jsonify({
        "code": 200,
        "message": "获取functioncall提示词成功",
        "data": {
            "prompt": prompt
        }
    })

def detect_functioncall(content):
    """检测响应中是否包含functioncall，支持单个或批量"""
    try:
        # 移除可能的markdown代码块标记
        clean_content = content.strip()
        
        # 处理可能重复的代码块
        if clean_content.count('```json') > 1:
            # 只取第一个代码块
            first_start = clean_content.find('```json')
            first_end = clean_content.find('```', first_start + 7)
            if first_end != -1:
                clean_content = clean_content[first_start:first_end+3]
        
        if clean_content.startswith('```json') and clean_content.endswith('```'):
            clean_content = clean_content[7:-3].strip()
        elif clean_content.startswith('```') and clean_content.endswith('```'):
            clean_content = clean_content[3:-3].strip()
        
        # 尝试解析JSON
        parsed_content = json.loads(clean_content)
        if parsed_content.get('toolcall'):
            return {'type': 'single', 'data': parsed_content['toolcall']}
        elif parsed_content.get('toolcalls'):
            return {'type': 'batch', 'data': parsed_content['toolcalls']}
    except Exception as e:
        print(f"检测functioncall异常: {str(e)}")
        # 尝试简单提取functioncall
        if 'toolcall' in content or 'toolcalls' in content:
            try:
                # 移除可能的markdown代码块标记
                clean_content = content.strip()
                
                # 处理可能重复的代码块
                if clean_content.count('```json') > 1:
                    # 只取第一个代码块
                    first_start = clean_content.find('```json')
                    first_end = clean_content.find('```', first_start + 7)
                    if first_end != -1:
                        clean_content = clean_content[first_start:first_end+3]
                
                if clean_content.startswith('```json') and clean_content.endswith('```'):
                    clean_content = clean_content[7:-3].strip()
                elif clean_content.startswith('```') and clean_content.endswith('```'):
                    clean_content = clean_content[3:-3].strip()
                
                # 检查是单个还是批量
                if '{"toolcall"' in clean_content:
                    # 提取单个toolcall部分
                    start_index = clean_content.find('{"toolcall"')
                    if start_index != -1:
                        # 找到所有闭合括号
                        open_brackets = 0
                        end_index = start_index
                        for i in range(start_index, len(clean_content)):
                            if clean_content[i] == '{':
                                open_brackets += 1
                            elif clean_content[i] == '}':
                                open_brackets -= 1
                                if open_brackets == 0:
                                    end_index = i + 1
                                    break
                        
                        if end_index > start_index:
                            toolcall_str = clean_content[start_index:end_index]
                            toolcall = json.loads(toolcall_str).get('toolcall')
                            return {'type': 'single', 'data': toolcall}
                elif '{"toolcalls"' in clean_content:
                    # 提取批量toolcalls部分
                    start_index = clean_content.find('{"toolcalls"')
                    if start_index != -1:
                        # 找到所有闭合括号
                        open_brackets = 0
                        end_index = start_index
                        for i in range(start_index, len(clean_content)):
                            if clean_content[i] == '{':
                                open_brackets += 1
                            elif clean_content[i] == '}':
                                open_brackets -= 1
                                if open_brackets == 0:
                                    end_index = i + 1
                                    break
                        
                        if end_index > start_index:
                            toolcalls_str = clean_content[start_index:end_index]
                            toolcalls = json.loads(toolcalls_str).get('toolcalls')
                            return {'type': 'batch', 'data': toolcalls}
            except Exception as e:
                print(f"提取functioncall异常: {str(e)}")
    
    return None

def execute_functioncall(function_name, params):
    """执行functioncall"""
    url = f"http://localhost:54311/api/functioncall/execute"
    headers = {
        'Content-Type': 'application/json'
    }
    data = {
        'function': function_name,
        'arguments': params
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result
    except Exception as e:
        print(f"执行functioncall异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def execute_batch_functioncall(function_calls):
    """执行批量functioncall"""
    url = f"http://localhost:54311/api/functioncall/execute"
    headers = {
        'Content-Type': 'application/json'
    }
    data = {
        'functions': function_calls
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result
    except Exception as e:
        print(f"执行批量functioncall异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def format_functioncall_result(result):
    """格式化functioncall执行结果"""
    result_text = f"FunctionCall执行结果:\n{json.dumps(result, ensure_ascii=False, indent=2)}"
    context_message = f"\n\n[FunctionCall Result]\n{result_text}"
    return context_message

# 存储对话历史的全局变量，使用session_id作为key
dialog_history = {}

@app.route('/chat-with-functioncall', methods=['POST'])
def chat_with_functioncall():
    """对话接口，处理完整的functioncall流程，包含完整的上下文管理"""
    try:
        # 接收前端发送的数据
        data = request.get_json()
        message = data.get('message', '')
        session_id = data.get('session_id', 'default')  # 使用session_id来区分不同的对话
        
        print("=" * 80)
        print(f"开始处理完整的FunctionCall流程，会话ID: {session_id}")
        print(f"用户提问: '{message}'")
        print("=" * 80)
        
        # 初始化对话历史
        if session_id not in dialog_history:
            dialog_history[session_id] = []
        
        # 添加用户输入到对话历史
        dialog_history[session_id].append({
            "role": "user",
            "content": message
        })
        
        # 构建完整的上下文
        context = "\n\n".join([
            f"{'用户' if item['role'] == 'user' else '助手'}: {item['content']}"
            for item in dialog_history[session_id]
        ])
        
        # 存储思考过程数据的列表
        thought_process = []
        
        # 调用大模型API获取响应
        print("\n步骤1: 调用大模型API获取响应")
        # 恢复真实大模型调用
        llm_response = call_llm_api_non_stream(context)
        if not llm_response:
            print("❌ 调用大模型API失败")
            return jsonify({"code": 500, "message": "调用大模型API失败"})
        
        # 提取大模型响应内容
        content = ""
        if "output" in llm_response:
            for item in llm_response["output"]:
                if item.get("type") == "message" and item.get("role") == "assistant":
                    item_content = item.get("content", [])
                    for content_item in item_content:
                        if content_item.get("type") == "output_text":
                            content = content_item.get("text", "")
        
        print(f"大模型响应: {content}")
        
        # 添加大模型响应到对话历史
        dialog_history[session_id].append({
            "role": "assistant",
            "content": content
        })
        
        # 检测响应中是否包含functioncall
        print("\n步骤2: 检测响应中是否包含functioncall")
        toolcall = detect_functioncall(content)
        
        # 循环处理functioncall，直到响应不包含functioncall
        while toolcall:
            # 处理单个工具调用
            if toolcall['type'] == 'single':
                single_toolcall = toolcall['data']
                print(f"检测到单个toolcall: {single_toolcall}")
                
                # 【functioncall调试】提取并存储thought内容
                if 'thought' in single_toolcall:
                    print(f"【functioncall调试】提取到thought内容: {single_toolcall['thought']}")
                    thought_process.append(single_toolcall['thought'])
                
                # 执行functioncall
                print("\n步骤3: 执行functioncall")
                function_result = execute_functioncall(single_toolcall['name'], single_toolcall['params'])
                if not function_result:
                    print("❌ 执行functioncall失败")
                    return jsonify({"code": 500, "message": "执行functioncall失败"})
                
                print(f"functioncall执行结果: {function_result}")
                
                # 【functioncall调试】添加工具调用信息
                toolcall_info = f"（调用{single_toolcall['name']}）"
                print(f"【functioncall调试】添加工具调用信息: {toolcall_info}")
                thought_process.append(toolcall_info)
                
                # 添加工具调用和执行结果到对话历史
                dialog_history[session_id].append({
                    "role": "assistant",
                    "content": f"工具调用: {single_toolcall['name']}\n参数: {json.dumps(single_toolcall['params'], ensure_ascii=False)}"
                })
                
                dialog_history[session_id].append({
                    "role": "system",
                    "content": f"工具调用结果: {json.dumps(function_result, ensure_ascii=False)}"
                })
            # 处理批量工具调用
            elif toolcall['type'] == 'batch':
                batch_toolcalls = toolcall['data']
                print(f"检测到批量toolcalls: {batch_toolcalls}")
                
                # 构建批量调用请求
                function_calls = []
                for call in batch_toolcalls:
                    # 【functioncall调试】提取并存储thought内容
                    if 'thought' in call:
                        print(f"【functioncall调试】提取到thought内容: {call['thought']}")
                        thought_process.append(call['thought'])
                    
                    function_calls.append({
                        'function': call['name'],
                        'arguments': call['params']
                    })
                
                # 执行批量functioncall
                print("\n步骤3: 执行批量functioncall")
                batch_result = execute_batch_functioncall(function_calls)
                if not batch_result:
                    print("❌ 执行批量functioncall失败")
                    return jsonify({"code": 500, "message": "执行批量functioncall失败"})
                
                print(f"批量functioncall执行结果: {batch_result}")
                
                # 【functioncall调试】添加工具调用信息
                for call in batch_toolcalls:
                    toolcall_info = f"（调用{call['name']}）"
                    print(f"【functioncall调试】添加工具调用信息: {toolcall_info}")
                    thought_process.append(toolcall_info)
                
                # 添加批量工具调用和执行结果到对话历史
                dialog_history[session_id].append({
                    "role": "assistant",
                    "content": f"批量工具调用: {[call['name'] for call in batch_toolcalls]}"
                })
                
                dialog_history[session_id].append({
                    "role": "system",
                    "content": f"批量工具调用结果: {json.dumps(batch_result, ensure_ascii=False)}"
                })
            
            # 构建完整的上下文（包含所有历史）
            context = "\n\n".join([
                f"{'用户' if item['role'] == 'user' else '助手' if item['role'] == 'assistant' else '系统'}: {item['content']}"
                for item in dialog_history[session_id]
            ])
            
            # 将执行结果返回给大模型
            print("\n步骤4: 将执行结果返回给大模型")
            # 恢复真实大模型调用
            llm_response = call_llm_api_non_stream(context)
            if not llm_response:
                print("❌ 调用大模型API失败")
                return jsonify({"code": 500, "message": "调用大模型API失败"})
            
            # 提取大模型响应内容
            content = ""
            if "output" in llm_response:
                for item in llm_response["output"]:
                    if item.get("type") == "message" and item.get("role") == "assistant":
                        item_content = item.get("content", [])
                        for content_item in item_content:
                            if content_item.get("type") == "output_text":
                                content = content_item.get("text", "")
            
            print(f"大模型响应: {content}")
            
            # 添加大模型响应到对话历史
            dialog_history[session_id].append({
                "role": "assistant",
                "content": content
            })
            
            # 检测响应中是否包含functioncall
            print("\n步骤5: 检测响应中是否包含functioncall")
            toolcall = detect_functioncall(content)
        
        # 当响应不包含functioncall时，返回最终回答
        print("\n步骤6: 得到最终回答")
        print(f"最终回答: {content}")
        print("=" * 80)
        
        # 【functioncall调试】思考过程提取完成
        print(f"【functioncall调试】思考过程提取完成，共{len(thought_process)}条数据")
        print(f"【functioncall调试】思考过程数据: {thought_process}")
        
        # 返回最终回答、session_id和思考过程
        response_data = {"code": 200, "message": content, "session_id": session_id, "thoughtProcess": thought_process}
        print(f"【functioncall调试】返回响应数据: {response_data}")
        return jsonify(response_data)
    except Exception as e:
        print(f"处理消息时发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        # 处理异常
        return jsonify({"code": 500, "message": f"处理消息时发生错误: {str(e)}"})

# 用于实时推送思考过程的SSE端点
@app.route('/chat-with-functioncall-stream', methods=['POST'])
def chat_with_functioncall_stream():
    """流式对话接口，实时推送思考过程"""
    # 先获取请求数据，避免在生成器中丢失上下文
    data = request.get_json()
    message = data.get('message', '')
    session_id = data.get('session_id', 'default')  # 使用session_id来区分不同的对话
    
    def generate():
        try:
            print("=" * 80)
            print(f"开始处理流式FunctionCall流程，会话ID: {session_id}")
            print(f"用户提问: '{message}'")
            print("=" * 80)
            
            # 初始化对话历史
            if session_id not in dialog_history:
                dialog_history[session_id] = []
            
            # 添加用户输入到对话历史
            dialog_history[session_id].append({
                "role": "user",
                "content": message
            })
            
            # 构建完整的上下文
            context = "\n\n".join([
                f"{'用户' if item['role'] == 'user' else '助手'}: {item['content']}"
                for item in dialog_history[session_id]
            ])
            
            # 存储思考过程数据的列表
            thought_process = []
            
            # 调用大模型API获取响应
            print("\n步骤1: 调用大模型API获取响应")
            # 恢复真实大模型调用
            llm_response = call_llm_api_non_stream(context)
            if not llm_response:
                print("❌ 调用大模型API失败")
                yield f"data: {json.dumps({'code': 500, 'message': '调用大模型API失败'})}\n\n"
                return
            
            # 提取大模型响应内容
            content = ""
            if "output" in llm_response:
                for item in llm_response["output"]:
                    if item.get("type") == "message" and item.get("role") == "assistant":
                        item_content = item.get("content", [])
                        for content_item in item_content:
                            if content_item.get("type") == "output_text":
                                content = content_item.get("text", "")
            
            print(f"大模型响应: {content}")
            
            # 添加大模型响应到对话历史
            dialog_history[session_id].append({
                "role": "assistant",
                "content": content
            })
            
            # 检测响应中是否包含functioncall
            print("\n步骤2: 检测响应中是否包含functioncall")
            toolcall = detect_functioncall(content)
            
            # 循环处理functioncall，直到响应不包含functioncall
            while toolcall:
                # 处理单个工具调用
                if toolcall['type'] == 'single':
                    single_toolcall = toolcall['data']
                    print(f"检测到单个toolcall: {single_toolcall}")
                    
                    # 【functioncall调试】提取并存储thought内容
                    if 'thought' in single_toolcall:
                        print(f"【functioncall调试】提取到thought内容: {single_toolcall['thought']}")
                        thought_process.append(single_toolcall['thought'])
                        # 实时推送思考过程
                        yield f"data: {json.dumps({'type': 'thought', 'content': single_toolcall['thought']})}\n\n"
                    
                    # 执行functioncall
                    print("\n步骤3: 执行functioncall")
                    function_result = execute_functioncall(single_toolcall['name'], single_toolcall['params'])
                    if not function_result:
                        print("❌ 执行functioncall失败")
                        yield f"data: {json.dumps({'code': 500, 'message': '执行functioncall失败'})}\n\n"
                        return
                    
                    print(f"functioncall执行结果: {function_result}")
                    
                    # 【functioncall调试】添加工具调用信息
                    toolcall_info = f"（调用{single_toolcall['name']}）"
                    print(f"【functioncall调试】添加工具调用信息: {toolcall_info}")
                    thought_process.append(toolcall_info)
                    # 实时推送工具调用信息
                    yield f"data: {json.dumps({'type': 'toolcall', 'content': toolcall_info})}\n\n"
                    
                    # 添加工具调用和执行结果到对话历史
                    dialog_history[session_id].append({
                        "role": "assistant",
                        "content": f"工具调用: {single_toolcall['name']}\n参数: {json.dumps(single_toolcall['params'], ensure_ascii=False)}"
                    })
                    
                    dialog_history[session_id].append({
                        "role": "system",
                        "content": f"工具调用结果: {json.dumps(function_result, ensure_ascii=False)}"
                    })
                # 处理批量工具调用
                elif toolcall['type'] == 'batch':
                    batch_toolcalls = toolcall['data']
                    print(f"检测到批量toolcalls: {batch_toolcalls}")
                    
                    # 构建批量调用请求
                    function_calls = []
                    for call in batch_toolcalls:
                        # 【functioncall调试】提取并存储thought内容
                        if 'thought' in call:
                            print(f"【functioncall调试】提取到thought内容: {call['thought']}")
                            thought_process.append(call['thought'])
                            # 实时推送思考过程
                            yield f"data: {json.dumps({'type': 'thought', 'content': call['thought']})}\n\n"
                        
                        function_calls.append({
                            'function': call['name'],
                            'arguments': call['params']
                        })
                    
                    # 执行批量functioncall
                    print("\n步骤3: 执行批量functioncall")
                    batch_result = execute_batch_functioncall(function_calls)
                    if not batch_result:
                        print("❌ 执行批量functioncall失败")
                        yield f"data: {json.dumps({'code': 500, 'message': '执行批量functioncall失败'})}\n\n"
                        return
                    
                    print(f"批量functioncall执行结果: {batch_result}")
                    
                    # 【functioncall调试】添加工具调用信息
                    for call in batch_toolcalls:
                        toolcall_info = f"（调用{call['name']}）"
                        print(f"【functioncall调试】添加工具调用信息: {toolcall_info}")
                        thought_process.append(toolcall_info)
                        # 实时推送工具调用信息
                        yield f"data: {json.dumps({'type': 'toolcall', 'content': toolcall_info})}\n\n"
                    
                    # 添加批量工具调用和执行结果到对话历史
                    dialog_history[session_id].append({
                        "role": "assistant",
                        "content": f"批量工具调用: {[call['name'] for call in batch_toolcalls]}"
                    })
                    
                    dialog_history[session_id].append({
                        "role": "system",
                        "content": f"批量工具调用结果: {json.dumps(batch_result, ensure_ascii=False)}"
                    })
                
                # 构建完整的上下文（包含所有历史）
                context = "\n\n".join([
                    f"{'用户' if item['role'] == 'user' else '助手' if item['role'] == 'assistant' else '系统'}: {item['content']}"
                    for item in dialog_history[session_id]
                ])
                
                # 将执行结果返回给大模型
                print("\n步骤4: 将执行结果返回给大模型")
                # 恢复真实大模型调用
                llm_response = call_llm_api_non_stream(context)
                if not llm_response:
                    print("❌ 调用大模型API失败")
                    yield f"data: {json.dumps({'code': 500, 'message': '调用大模型API失败'})}\n\n"
                    return
                
                # 提取大模型响应内容
                content = ""
                if "output" in llm_response:
                    for item in llm_response["output"]:
                        if item.get("type") == "message" and item.get("role") == "assistant":
                            item_content = item.get("content", [])
                            for content_item in item_content:
                                if content_item.get("type") == "output_text":
                                    content = content_item.get("text", "")
                
                print(f"大模型响应: {content}")
                
                # 添加大模型响应到对话历史
                dialog_history[session_id].append({
                    "role": "assistant",
                    "content": content
                })
                
                # 检测响应中是否包含functioncall
                print("\n步骤5: 检测响应中是否包含functioncall")
                toolcall = detect_functioncall(content)
            
            # 当响应不包含functioncall时，返回最终回答
            print("\n步骤6: 得到最终回答")
            print(f"最终回答: {content}")
            print("=" * 80)
            
            # 【functioncall调试】思考过程提取完成
            print(f"【functioncall调试】思考过程提取完成，共{len(thought_process)}条数据")
            print(f"【functioncall调试】思考过程数据: {thought_process}")
            
            # 返回最终回答、session_id和思考过程
            response_data = {"code": 200, "message": content, "session_id": session_id, "thoughtProcess": thought_process}
            print(f"【functioncall调试】返回响应数据: {response_data}")
            yield f"data: {json.dumps({'type': 'final', 'data': response_data})}\n\n"
        except Exception as e:
            print(f"处理消息时发生错误: {str(e)}")
            import traceback
            traceback.print_exc()
            # 处理异常
            yield f"data: {json.dumps({'code': 500, 'message': f'处理消息时发生错误: {str(e)}'})}\n\n"
    
    return app.response_class(generate(), mimetype='text/event-stream')

def init_default_sensors():
    """
    初始化默认传感器配置
    为每个种植区添加默认传感器
    """
    from flask_models import Greenhouse, Sensor
    
    # 默认传感器配置
    DEFAULT_SENSORS = [
        {
            "name": "空气温度传感器",
            "sensor_type": "空气温度传感器",
            "position": "大棚中央",
            "alert_threshold": 35.0,
            "status": 1  # 默认为开启
        },
        {
            "name": "空气湿度传感器",
            "sensor_type": "空气湿度传感器",
            "position": "大棚中央",
            "alert_threshold": 90.0,
            "status": 1
        },
        {
            "name": "二氧化碳浓度传感器",
            "sensor_type": "二氧化碳浓度传感器",
            "position": "大棚中央",
            "alert_threshold": 1000.0,
            "status": 1
        },
        {
            "name": "光照传感器",
            "sensor_type": "光照传感器",
            "position": "大棚顶部",
            "alert_threshold": 100.0,
            "status": 1
        },
        {
            "name": "土壤温度传感器",
            "sensor_type": "土壤温度传感器",
            "position": "土壤表层",
            "alert_threshold": 30.0,
            "status": 1
        },
        {
            "name": "土壤湿度传感器",
            "sensor_type": "土壤湿度传感器",
            "position": "土壤表层",
            "alert_threshold": 80.0,
            "status": 1
        }
    ]
    
    with app.app_context():
        try:
            # 获取所有大棚
            greenhouses = Greenhouse.query.all()
            print(f"找到 {len(greenhouses)} 个大棚")
            
            for greenhouse in greenhouses:
                print(f"\n处理大棚: {greenhouse.name} (ID: {greenhouse.id})")
                
                # 检查是否已存在传感器
                existing_sensors = Sensor.query.filter_by(greenhouse_id=greenhouse.id).all()
                if existing_sensors:
                    print(f"大棚已有 {len(existing_sensors)} 个传感器，跳过初始化")
                    continue
                
                # 添加默认传感器
                for sensor_config in DEFAULT_SENSORS:
                    sensor = Sensor(
                        name=sensor_config["name"],
                        sensor_type=sensor_config["sensor_type"],
                        position=sensor_config["position"],
                        greenhouse_id=greenhouse.id,
                        alert_threshold=sensor_config["alert_threshold"],
                        status=sensor_config["status"]
                    )
                    db.session.add(sensor)
                    print(f"添加传感器: {sensor_config['name']}")
                
                # 提交事务
                db.session.commit()
                print(f"大棚 {greenhouse.name} 传感器初始化完成")
            
            print("\n传感器初始化完成！")
        except Exception as e:
            print(f"初始化传感器时出错: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass

if __name__ == '__main__':
    print("=" * 80)
    print("正在启动智能农业后端服务...")
    print(f"监听地址: {LISTEN_HOST}:{LISTEN_PORT}")
    print("=" * 80)
    
    try:
        activate_job()
        print("✅ 定时任务已激活")
        
        # 初始化默认传感器配置
        init_default_sensors()
        print("✅ 默认传感器配置已初始化")
        
        print("\n🚀 服务启动中...")
        app.run(host=LISTEN_HOST, port=LISTEN_PORT, debug=False)
    except Exception as e:
        print(f"❌ 服务启动失败: {str(e)}")
        import traceback
        traceback.print_exc()

    # server = pywsgi.WSGIServer(
    #     (LISTEN_HOST, LISTEN_PORT), app, handler_class=WebSocketHandler)
    # print("serving flask socket at {}:{}".format(LISTEN_HOST, LISTEN_PORT))
    # server.serve_forever()
