import requests
import json

# 后端API基础URL
BASE_URL = "http://localhost:54311"

# 测试传感器类型列表获取
def test_sensor_type_list():
    print("\n=== 测试获取传感器类型列表 ===")
    url = f"{BASE_URL}/sensor/listtype"
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

# 测试获取所有传感器列表
def test_sensor_list():
    print("\n=== 测试获取所有传感器列表 ===")
    url = f"{BASE_URL}/sensor/list"
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

# 测试创建传感器
def test_create_sensor():
    print("\n=== 测试创建传感器 ===")
    url = f"{BASE_URL}/sensor/insert"
    data = {
        "name": "测试传感器",
        "sensor_type": "空气温度传感器",
        "position": "大棚1",
        "greenhouse_id": 1,
        "alert_threshold": "25"
    }
    try:
        response = requests.post(url, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

# 测试更新传感器
def test_update_sensor():
    print("\n=== 测试更新传感器 ===")
    url = f"{BASE_URL}/sensor/update"
    data = {
        "id": 1,
        "name": "更新后的传感器",
        "sensor_type": "空气温度传感器",
        "position": "大棚1",
        "greenhouse_id": 1,
        "alert_threshold": "26"
    }
    try:
        response = requests.post(url, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

# 测试删除传感器
def test_delete_sensor():
    print("\n=== 测试删除传感器 ===")
    url = f"{BASE_URL}/sensor/delete"
    data = {
        "id": 1
    }
    try:
        response = requests.post(url, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

# 运行所有测试
def run_all_tests():
    print("开始测试传感器管理API...")
    tests = [
        test_sensor_type_list,
        test_sensor_list,
        test_create_sensor,
        test_update_sensor,
        test_delete_sensor
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n=== 测试结果汇总 ===")
    print(f"总测试数: {len(tests)}")
    print(f"通过测试数: {sum(results)}")
    print(f"失败测试数: {len(tests) - sum(results)}")
    
    if all(results):
        print("所有测试通过！")
    else:
        print("部分测试失败！")

if __name__ == "__main__":
    run_all_tests()