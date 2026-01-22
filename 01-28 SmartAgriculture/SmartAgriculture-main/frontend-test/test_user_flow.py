import requests
import json
import time

# 测试配置
BASE_URL = "http://localhost:54311"
TIMEOUT = 10

# 创建会话对象，用于保持登录状态
admin_session = requests.Session()
user_session = requests.Session()

def test_endpoint(session, endpoint, method="GET", data=None, expected_code=200, description=""):
    """测试单个API端点"""
    print(f"\n=== 测试 {description} ===")
    print(f"请求: {method} {endpoint}")
    
    try:
        if method == "POST":
            response = session.post(f"{BASE_URL}{endpoint}", json=data, timeout=TIMEOUT)
        elif method == "PUT":
            response = session.put(f"{BASE_URL}{endpoint}", json=data, timeout=TIMEOUT)
        else:
            response = session.get(f"{BASE_URL}{endpoint}", timeout=TIMEOUT)
        
        response_data = response.json()
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response_data, indent=2)}")
        
        if response_data.get('code') == expected_code:
            print(f"✓ {description} 测试通过")
            return True, response_data
        else:
            print(f"✗ {description} 测试失败，预期code {expected_code}，实际code {response_data.get('code')}")
            return False, response_data
    except Exception as e:
        print(f"✗ {description} 测试失败，发生错误: {e}")
        return False, str(e)

def main():
    """主测试函数，测试完整用户流程"""
    print("开始测试完整用户系统流程")
    print("==================================")
    
    success_count = 0
    total_tests = 12
    test_user = f"testuser_{int(time.time())}"
    test_password = "testpassword"
    new_user_id = None
    
    # 1. 测试普通用户注册
    register_data = {
        "username": test_user,
        "password": test_password
    }
    success, _ = test_endpoint(
        requests.Session(),  # 注册不需要登录
        "/admin/register",
        method="POST",
        data=register_data,
        expected_code=200,
        description="普通用户注册"
    )
    if success:
        success_count += 1
    
    # 2. 测试管理员登录
    admin_login_data = {
        "username": "admin",
        "password": "admin"
    }
    success, login_response = test_endpoint(
        admin_session,
        "/admin/login",
        method="POST",
        data=admin_login_data,
        expected_code=200,
        description="管理员登录"
    )
    if success:
        success_count += 1
    
    # 3. 测试获取用户列表，查找刚注册的用户
    success, user_list_response = test_endpoint(
        admin_session,
        f"/admin/list?username={test_user}&pageNum=1&pageSize=10",
        method="GET",
        expected_code=200,
        description="获取用户列表查找刚注册用户"
    )
    if success:
        users = user_list_response.get('data', {}).get('records', [])
        if users:
            new_user_id = users[0].get('id')
            print(f"找到刚注册的用户，ID: {new_user_id}")
        success_count += 1
    
    # 4. 测试管理员审核通过该用户
    if new_user_id:
        approve_data = {
            "id": new_user_id
        }
        success, _ = test_endpoint(
            admin_session,
            "/admin/approve-user",
            method="PUT",
            data=approve_data,
            expected_code=200,
            description="管理员审核通过用户"
        )
        if success:
            success_count += 1
    else:
        print("✗ 管理员审核通过用户 测试跳过，未找到新用户")
    
    # 5. 测试普通用户登录
    user_login_data = {
        "username": test_user,
        "password": test_password
    }
    success, _ = test_endpoint(
        user_session,
        "/admin/login",
        method="POST",
        data=user_login_data,
        expected_code=200,
        description="普通用户登录"
    )
    if success:
        success_count += 1
    
    # 6. 测试普通用户获取自己的信息
    success, _ = test_endpoint(
        user_session,
        "/admin/info",
        method="GET",
        expected_code=200,
        description="普通用户获取自身信息"
    )
    if success:
        success_count += 1
    
    # 7. 测试访问首页所需的大棚列表API
    success, _ = test_endpoint(
        user_session,
        "/api/greenhouse/list",
        method="GET",
        expected_code=200,
        description="获取大棚列表（首页所需）"
    )
    if success:
        success_count += 1
    
    # 8. 测试访问实时数据API
    realtime_data = {
        "greenhouse_id": 1,
        "show_predict": True
    }
    success, _ = test_endpoint(
        user_session,
        "/api/sensordata/realtime",
        method="POST",
        data=realtime_data,
        expected_code=200,
        description="获取实时数据（首页所需）"
    )
    if success:
        success_count += 1
    
    # 9. 测试停止实时数据
    success, _ = test_endpoint(
        user_session,
        "/api/sensordata/stop",
        method="POST",
        expected_code=200,
        description="停止实时数据"
    )
    if success:
        success_count += 1
    
    # 10. 测试获取历史数据
    history_data = {
        "greenhouse_id": 1,
        "start_date": "2026-01-20 00:00",
        "end_date": "2026-01-21 23:59",
        "show_predict": True
    }
    success, _ = test_endpoint(
        user_session,
        "/api/sensordata/history",
        method="POST",
        data=history_data,
        expected_code=200,
        description="获取历史数据"
    )
    if success:
        success_count += 1
    
    # 11. 测试普通用户登出
    success, _ = test_endpoint(
        user_session,
        "/admin/logout",
        method="POST",
        expected_code=200,
        description="普通用户登出"
    )
    if success:
        success_count += 1
    
    # 12. 测试管理员登出
    success, _ = test_endpoint(
        admin_session,
        "/admin/logout",
        method="POST",
        expected_code=200,
        description="管理员登出"
    )
    if success:
        success_count += 1
    
    # 输出测试结果
    print("\n==================================")
    print(f"测试完成，共 {total_tests} 个测试，成功 {success_count} 个")
    if success_count == total_tests:
        print("✓ 所有测试通过！完整用户系统流程正常")
    else:
        print(f"✗ 有 {total_tests - success_count} 个测试失败！")
    
    return success_count == total_tests

if __name__ == "__main__":
    main()
