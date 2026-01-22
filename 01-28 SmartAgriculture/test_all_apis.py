import requests
import json

# 后端API基础URL
BASE_URL = "http://localhost:54311"

# 测试结果统计
test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0
}

# 测试函数装饰器，用于统计测试结果
def test_decorator(func):
    def wrapper(*args, **kwargs):
        test_results["total"] += 1
        try:
            result = func(*args, **kwargs)
            if result:
                test_results["passed"] += 1
            else:
                test_results["failed"] += 1
            return result
        except Exception as e:
            test_results["failed"] += 1
            print(f"测试失败: {e}")
            return False
    return wrapper

# ===================== 传感器管理API测试 =====================

# 测试传感器类型列表获取
@test_decorator
def test_sensor_type_list():
    print("\n=== 测试获取传感器类型列表 ===")
    url = f"{BASE_URL}/sensor/listtype"
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

# 测试获取所有传感器列表
@test_decorator
def test_sensor_list():
    print("\n=== 测试获取所有传感器列表 ===")
    url = f"{BASE_URL}/sensor/list"
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

# ===================== 大棚管理API测试 =====================

# 测试获取所有大棚列表
@test_decorator
def test_greenhouse_list():
    print("\n=== 测试获取所有大棚列表 ===")
    url = f"{BASE_URL}/greenhouse/list"
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

# ===================== 农产品种植物管理API测试 =====================

# 测试获取所有农产品种植物列表
@test_decorator
def test_farmproduct_list():
    print("\n=== 测试获取所有农产品种植物列表 ===")
    url = f"{BASE_URL}/farmproduct/list"
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

# ===================== 运行所有测试 =====================

def run_all_tests():
    print("开始测试所有API...")
    
    # 运行所有测试
    test_sensor_type_list()
    test_sensor_list()
    test_greenhouse_list()
    test_farmproduct_list()
    
    # 输出测试结果
    print("\n=== 测试结果汇总 ===")
    print(f"总测试数: {test_results['total']}")
    print(f"通过测试数: {test_results['passed']}")
    print(f"失败测试数: {test_results['failed']}")
    
    if test_results['failed'] == 0:
        print("所有测试通过！")
    else:
        print("部分测试失败！")

if __name__ == "__main__":
    run_all_tests()