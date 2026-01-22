import requests
import json
from datetime import datetime, timedelta
import socket

# 配置测试参数
BASE_URL = 'http://localhost:54311/api/sensordata/history'
GREENHOUSE_ID = 1
PORT = 54311

# 检查服务器是否在监听指定端口
def check_server_listening(host, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        result = s.connect_ex((host, port))
        s.close()
        return result == 0
    except Exception as e:
        print(f"检查服务器监听状态时发生异常: {str(e)}")
        return False

# 获取当前时间
now = datetime.now()
# 设置开始时间为当前时间前1小时
start_date = (now - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')
# 设置结束时间为当前时间后1小时（超过数据库最新时间）
end_date = (now + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')

# 测试请求数据
test_data = {
    'greenhouse_id': GREENHOUSE_ID,
    'start_date': start_date,
    'end_date': end_date,
    'show_predict': True,
    'smooth_method': 'median'
}

print(f"=== 测试历史数据API ===")
print(f"请求URL: {BASE_URL}")
print(f"大棚ID: {GREENHOUSE_ID}")
print(f"开始时间: {start_date}")
print(f"结束时间: {end_date}")
print(f"预测开关: {test_data['show_predict']}")
print(f"平滑算法: {test_data['smooth_method']}")

# 检查服务器是否在监听指定端口
is_listening = check_server_listening('localhost', PORT)
print(f"\n服务器是否在监听 {PORT} 端口: {is_listening}")

if not is_listening:
    print("\n=== 测试失败 ===")
    print(f"服务器没有在监听 {PORT} 端口，请检查服务器是否已经启动")
    exit(1)

try:
    # 发送请求
    print(f"\n正在发送请求...")
    response = requests.post(BASE_URL, json=test_data, timeout=10)
    
    print(f"\n=== 响应结果 ===")
    print(f"状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    print(f"响应内容类型: {response.headers.get('Content-Type')}")
    print(f"响应内容长度: {len(response.text)}")
    
    # 打印响应内容（无论是否为JSON）
    print(f"\n响应内容:")
    print(response.text)
    
    # 尝试解析JSON响应
    try:
        response_data = response.json()
        print(f"\n响应数据 (JSON格式):")
        print(json.dumps(response_data, indent=2, ensure_ascii=False))
        
        # 检查响应数据结构
        if response.status_code == 200:
            print(f"\n=== 测试通过 ===")
            print(f"成功获取历史数据，包含预测数据")
            print(f"返回的图表数据: {list(response_data['data'].keys())}")
            
            # 检查每个图表的数据行数
            for chart_key, chart_data in response_data['data'].items():
                print(f"{chart_key} 数据行数: {len(chart_data['rows'])}")
        else:
            print(f"\n=== 测试失败 ===")
            print(f"获取历史数据失败，错误信息: {response_data['message']}")
    except json.JSONDecodeError:
        print(f"\n=== JSON解析失败 ===")
        print("响应不是有效的JSON格式")
        # 检查响应内容是否是HTML错误页面
        if '<!doctype html>' in response.text:
            print("响应是HTML错误页面，可能是服务器内部错误")
        
except requests.exceptions.Timeout:
    print(f"\n=== 测试异常 ===")
    print("请求超时，服务器没有在规定时间内响应")
except requests.exceptions.ConnectionError:
    print(f"\n=== 测试异常 ===")
    print("连接错误，无法连接到服务器")
except Exception as e:
    print(f"\n=== 测试异常 ===")
    print(f"发送请求时发生异常: {str(e)}")
    import traceback
    traceback.print_exc()
