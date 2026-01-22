import requests
import json

# 配置测试参数
BASE_URL = 'http://localhost:54311/api/test'

# 测试请求数据
test_data = {
    'test_key': 'test_value',
    'number': 123,
    'boolean': True
}

print(f"=== 测试POST路由 ===")
print(f"请求URL: {BASE_URL}")
print(f"请求数据: {test_data}")

try:
    # 发送请求
    response = requests.post(BASE_URL, json=test_data, timeout=10)
    
    print(f"\n=== 响应结果 ===")
    print(f"状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    print(f"响应内容类型: {response.headers.get('Content-Type')}")
    
    # 打印响应内容
    print(f"\n响应内容:")
    print(response.text)
    
    # 尝试解析响应数据
    try:
        response_data = response.json()
        print(f"\n响应数据:")
        print(json.dumps(response_data, indent=2, ensure_ascii=False))
        
        # 检查响应数据结构
        if response.status_code == 200:
            print(f"\n=== 测试通过 ===")
            print(f"成功调用测试路由")
        else:
            print(f"\n=== 测试失败 ===")
            print(f"调用测试路由失败，错误信息: {response_data['message']}")
    except json.JSONDecodeError:
        print(f"\n=== JSON解析失败 ===")
        print(f"响应不是有效的JSON格式")
        
except Exception as e:
    print(f"\n=== 测试异常 ===")
    print(f"发送请求时发生异常: {str(e)}")
    import traceback
    traceback.print_exc()