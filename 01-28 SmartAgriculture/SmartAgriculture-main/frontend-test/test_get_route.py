import requests

# 配置测试参数
BASE_URL = 'http://localhost:54311/api'

print(f"=== 测试GET路由 ===")
print(f"请求URL: {BASE_URL}")

try:
    # 发送请求
    response = requests.get(BASE_URL, timeout=10)
    
    print(f"\n=== 响应结果 ===")
    print(f"状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    print(f"响应内容类型: {response.headers.get('Content-Type')}")
    
    # 打印响应内容
    print(f"\n响应内容:")
    print(response.text)
    
    # 检查响应数据结构
    if response.status_code == 200:
        print(f"\n=== 测试通过 ===")
        print(f"成功调用GET路由")
    else:
        print(f"\n=== 测试失败 ===")
        print(f"调用GET路由失败")
        
except Exception as e:
    print(f"\n=== 测试异常 ===")
    print(f"发送请求时发生异常: {str(e)}")
    import traceback
    traceback.print_exc()