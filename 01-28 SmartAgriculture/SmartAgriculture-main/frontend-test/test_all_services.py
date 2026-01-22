#!/usr/bin/env python3
"""
带有超时限制的服务测试脚本（包含所有服务）
"""

import requests
import json
import time
import concurrent.futures

# 测试配置
timeout_seconds = 10  # 超时时间，单位为秒
max_workers = 10  # 最大并发数

# 测试用例
test_cases = [
    # 主后端API测试
    {
        "name": "主后端基础API",
        "url": "http://localhost:54311/api",
        "method": "GET",
        "expected_status": 200
    },
    {
        "name": "主后端大棚列表API",
        "url": "http://localhost:54311/api/greenhouse/list",
        "method": "POST",
        "expected_status": 200
    },
    
    # 前端测试
    {
        "name": "前端页面",
        "url": "http://localhost:8090",
        "method": "GET",
        "expected_status": 200
    },
    {
        "name": "前端代理API",
        "url": "http://localhost:8090/api/greenhouse/list",
        "method": "POST",
        "expected_status": 200
    },
    
    # 调试页独立API测试
    {
        "name": "调试页API-大棚列表",
        "url": "http://localhost:8001/api/greenhouses",
        "method": "GET",
        "expected_status": 200
    },
    {
        "name": "调试页API-传感器类型",
        "url": "http://localhost:8001/api/sensor_types",
        "method": "GET",
        "expected_status": 200
    },
    
    # 调试页HTTP服务器测试
    {
        "name": "调试页",
        "url": "http://localhost:8000",
        "method": "GET",
        "expected_status": 200
    }
]

def test_api(endpoint):
    """测试单个API端点，带有超时限制"""
    name = endpoint["name"]
    url = endpoint["url"]
    method = endpoint["method"]
    expected_status = endpoint["expected_status"]
    
    start_time = time.time()
    
    try:
        print(f"测试: {name} ({url}) - 方法: {method}")
        
        # 发送请求，设置超时时间
        if method == "POST":
            response = requests.post(url, timeout=timeout_seconds)
        else:
            response = requests.get(url, timeout=timeout_seconds)
        
        # 计算响应时间
        response_time = time.time() - start_time
        
        # 检查响应状态码
        if response.status_code == expected_status:
            # 尝试解析JSON响应
            try:
                data = response.json()
                print(f"✓ {name} - 成功！状态码: {response.status_code}, 响应时间: {response_time:.2f}s, 有效JSON: 是")
            except json.JSONDecodeError:
                print(f"✓ {name} - 成功！状态码: {response.status_code}, 响应时间: {response_time:.2f}s, 有效JSON: 否")
            
            return {
                "name": name,
                "status": "success",
                "status_code": response.status_code,
                "response_time": response_time
            }
        else:
            print(f"✗ {name} - 失败！期望状态码: {expected_status}, 实际状态码: {response.status_code}, 响应时间: {response_time:.2f}s")
            return {
                "name": name,
                "status": "failure",
                "status_code": response.status_code,
                "expected_status": expected_status,
                "response_time": response_time
            }
            
    except requests.exceptions.Timeout:
        response_time = time.time() - start_time
        print(f"✗ {name} - 超时！超过 {timeout_seconds} 秒未响应, 响应时间: {response_time:.2f}s")
        return {
            "name": name,
            "status": "timeout",
            "timeout_seconds": timeout_seconds,
            "response_time": response_time
        }
    except requests.exceptions.ConnectionError as e:
        response_time = time.time() - start_time
        print(f"✗ {name} - 连接错误: {e}, 响应时间: {response_time:.2f}s")
        return {
            "name": name,
            "status": "connection_error",
            "error": str(e),
            "response_time": response_time
        }
    except Exception as e:
        response_time = time.time() - start_time
        print(f"✗ {name} - 其他错误: {e}, 响应时间: {response_time:.2f}s")
        return {
            "name": name,
            "status": "error",
            "error": str(e),
            "response_time": response_time
        }

def main():
    """主测试函数"""
    print("=== 所有服务测试脚本 ===")
    print(f"超时限制: {timeout_seconds} 秒")
    print(f"最大并发数: {max_workers}")
    print(f"开始测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 使用线程池并发测试
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有测试任务
        future_to_test = {
            executor.submit(test_api, test_case): test_case 
            for test_case in test_cases
        }
        
        # 收集测试结果
        results = []
        for future in concurrent.futures.as_completed(future_to_test):
            test_case = future_to_test[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"✗ {test_case['name']} - 测试执行错误: {e}")
                results.append({
                    "name": test_case["name"],
                    "status": "execution_error",
                    "error": str(e)
                })
    
    print("\n" + "=" * 60)
    print("=== 测试结果汇总 ===")
    
    # 统计结果
    total = len(results)
    success = sum(1 for r in results if r["status"] == "success")
    failure = sum(1 for r in results if r["status"] == "failure")
    timeout = sum(1 for r in results if r["status"] == "timeout")
    error = sum(1 for r in results if r["status"] in ["connection_error", "error", "execution_error"])
    
    # 打印统计信息
    print(f"总测试用例: {total}")
    print(f"成功: {success}")
    print(f"失败: {failure}")
    print(f"超时: {timeout}")
    print(f"错误: {error}")
    
    # 打印详细结果
    print("\n详细结果:")
    for result in results:
        status = result["status"]
        name = result["name"]
        
        if status == "success":
            print(f"✓ {name}: 成功 (状态码: {result['status_code']}, 响应时间: {result['response_time']:.2f}s)")
        elif status == "failure":
            print(f"✗ {name}: 失败 (期望状态码: {result['expected_status']}, 实际状态码: {result['status_code']})")
        elif status == "timeout":
            print(f"⌛ {name}: 超时 (超过 {result['timeout_seconds']} 秒未响应)")
        else:
            print(f"✗ {name}: 错误 ({result.get('error', '未知错误')})")
    
    # 最终状态
    if success == total:
        print("\n🎉 所有服务测试通过！")
    else:
        print(f"\n⚠️  测试失败，{success}/{total} 个服务通过测试")
    
    print("\n" + "=" * 60)
    print(f"测试结束时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()