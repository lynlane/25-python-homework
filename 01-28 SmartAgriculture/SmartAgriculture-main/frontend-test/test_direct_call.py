import sys
import os

# 将项目根目录添加到Python路径
sys.path.append('c:\Users\Lynlane\Documents\_Programmes\2025\25-python-homework\01-28 SmartAgriculture\SmartAgriculture-main\smartalg')

from datetime import datetime, timedelta

# 模拟Flask请求
class MockRequest:
    def __init__(self, json_data):
        self._json = json_data
        self.data = json.dumps(json_data).encode('utf-8')
        self.headers = {'Content-Type': 'application/json'}
        self.method = 'POST'
        self.url = 'http://localhost:54311/api/sensordata/history'
    
    def is_json(self):
        return True
    
    def get_json(self):
        return self._json

# 导入Flask应用和相关模块
from flask_models import app, db
from sensor_data import history_sensordata

# 获取当前时间
now = datetime.now()
# 设置开始时间为当前时间前1小时
start_date = (now - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')
# 设置结束时间为当前时间后1小时（超过数据库最新时间）
end_date = (now + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')

# 测试请求数据
test_data = {
    'greenhouse_id': 1,
    'start_date': start_date,
    'end_date': end_date,
    'show_predict': True,
    'smooth_method': 'median'
}

print(f"=== 测试直接调用history_sensordata函数 ===")
print(f"请求数据: {test_data}")

# 使用Flask测试客户端直接调用API
try:
    with app.test_client() as client:
        response = client.post('/api/sensordata/history', json=test_data)
        
        print(f"\n=== 响应结果 ===")
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容: {response.data.decode('utf-8')}")
        
        if response.status_code == 200:
            print(f"\n=== 测试通过 ===")
            print(f"成功调用历史数据API")
        else:
            print(f"\n=== 测试失败 ===")
            print(f"调用历史数据API失败，状态码: {response.status_code}")
except Exception as e:
    print(f"\n=== 测试异常 ===")
    print(f"异常信息: {str(e)}")
    import traceback
    traceback.print_exc()