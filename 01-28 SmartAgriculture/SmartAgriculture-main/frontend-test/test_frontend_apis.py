#!/usr/bin/env python3
"""
测试前端需要访问的特定API端点
"""

import requests
import json

# API测试URLs
test_urls = [
    "http://localhost:54311/api",  # 基础API测试
    "http://localhost:54311/api/greenhouse/list",  # 大棚列表API
]

def test_api_endpoint(url):
    """测试单个API端点"""
    print(f"\n测试API端点: {url}")
    
    try:
        # 发送请求
        if "greenhouse/list" in url:
            # 大棚列表API支持GET和POST请求
            response = requests.post(url, timeout=10)
        else:
            response = requests.get(url, timeout=10)
        
        # 检查响应状态码
        if response.status_code == 200:
            print(f"✓ API访问成功！状态码: {response.status_code}")
            
            # 尝试解析JSON响应
            try:
                data = response.json()
                print(f"✓ 响应是有效的JSON")
                print(f"响应结构: {json.dumps(data, indent=2, ensure_ascii=False)}")
            except json.JSONDecodeError:
                print(f"✗ 响应不是有效的JSON")
                print(f"响应内容: {response.text}")
                
            return True
        else:
            print(f"✗ API访问失败！状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError as e:
        print(f"✗ 连接错误: {e}")
        return False
    except Exception as e:
        print(f"✗ 其他错误: {e}")
        return False

if __name__ == "__main__":
    print("开始测试前端需要访问的API端点...")
    
    for url in test_urls:
        test_api_endpoint(url)
    
    print("\n所有API端点测试完成！")