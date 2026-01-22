import http.client
import json
import time

# 测试配置
BASE_URL = "localhost"
PORT = 54311
TIMEOUT = 10

def test_endpoint(endpoint, method="GET", data=None, expected_status=200, description=""):
    """测试单个API端点"""
    print(f"\n=== 测试 {description} ===")
    print(f"请求: {method} {endpoint}")
    
    conn = http.client.HTTPConnection(BASE_URL, PORT, timeout=TIMEOUT)
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        if method == "POST" or method == "PUT":
            conn.request(method, endpoint, body=json.dumps(data), headers=headers)
        else:
            conn.request(method, endpoint, headers=headers)
        
        response = conn.getresponse()
        response_data = response.read().decode()
        
        print(f"状态码: {response.status}")
        print(f"响应内容: {response_data}")
        
        if response.status == expected_status:
            print(f"✓ {description} 测试通过")
            return True, response_data
        else:
            print(f"✗ {description} 测试失败，预期状态码 {expected_status}，实际状态码 {response.status}")
            return False, response_data
    except Exception as e:
        print(f"✗ {description} 测试失败，发生错误: {e}")
        return False, str(e)
    finally:
        conn.close()

def main():
    """主测试函数"""
    print("开始测试后端API功能")
    print("==================================")
    
    success_count = 0
    total_tests = 8
    
    # 1. 测试用户注册
    register_data = {
        "username": f"testuser_{int(time.time())}",
        "password": "testpassword"
    }
    success, _ = test_endpoint(
        "/admin/register",
        method="POST",
        data=register_data,
        expected_status=200,
        description="用户注册"
    )
    if success:
        success_count += 1
    
    # 2. 测试管理员登录
    login_data = {
        "username": "admin",
        "password": "admin"
    }
    success, login_response = test_endpoint(
        "/admin/login",
        method="POST",
        data=login_data,
        expected_status=200,
        description="管理员登录"
    )
    if success:
        success_count += 1
    
    # 3. 测试获取用户列表
    success, _ = test_endpoint(
        "/admin/list?pageNum=1&pageSize=10",
        method="GET",
        expected_status=200,
        description="获取用户列表"
    )
    if success:
        success_count += 1
    
    # 4. 测试获取大棚列表
    success, _ = test_endpoint(
        "/api/greenhouse/list",
        method="GET",
        expected_status=200,
        description="获取大棚列表"
    )
    if success:
        success_count += 1
    
    # 5. 测试获取历史数据
    history_data = {
        "greenhouse_id": 1,
        "start_date": "2026-01-20 00:00",
        "end_date": "2026-01-21 23:59",
        "show_predict": True
    }
    success, _ = test_endpoint(
        "/api/sensordata/history",
        method="POST",
        data=history_data,
        expected_status=200,
        description="获取历史数据"
    )
    if success:
        success_count += 1
    
    # 6. 测试获取实时数据
    realtime_data = {
        "greenhouse_id": 1,
        "show_predict": True
    }
    success, _ = test_endpoint(
        "/api/sensordata/realtime",
        method="POST",
        data=realtime_data,
        expected_status=200,
        description="获取实时数据"
    )
    if success:
        success_count += 1
    
    # 7. 测试停止实时数据
    success, _ = test_endpoint(
        "/api/sensordata/stop",
        method="POST",
        expected_status=200,
        description="停止实时数据"
    )
    if success:
        success_count += 1
    
    # 8. 测试用户登出
    success, _ = test_endpoint(
        "/admin/logout",
        method="POST",
        expected_status=200,
        description="用户登出"
    )
    if success:
        success_count += 1
    
    # 输出测试结果
    print("\n==================================")
    print(f"测试完成，共 {total_tests} 个测试，成功 {success_count} 个")
    if success_count == total_tests:
        print("✓ 所有测试通过！后端API功能正常")
    else:
        print(f"✗ 有 {total_tests - success_count} 个测试失败！")

if __name__ == "__main__":
    main()
