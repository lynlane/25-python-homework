#!/usr/bin/env python3
"""
测试前端服务器的代理功能
"""

import requests
import json

# 前端服务器URL和代理API端点
frontend_url = "http://localhost:8090"
proxy_api_url = f"{frontend_url}/api/greenhouse/list"

def test_proxy_functionality():
    """测试前端服务器的代理功能"""
    print(f"测试前端服务器代理功能")
    print(f"前端服务器URL: {frontend_url}")
    print(f"代理API端点: {proxy_api_url}")
    
    try:
        # 发送请求到前端服务器的代理API端点
        response = requests.post(proxy_api_url, timeout=10)
        
        # 检查响应状态码
        if response.status_code == 200:
            print(f"✓ 前端代理访问成功！状态码: {response.status_code}")
            
            # 尝试解析JSON响应
            try:
                data = response.json()
                print(f"✓ 响应是有效的JSON")
                print(f"响应结构: {json.dumps(data, indent=2, ensure_ascii=False)}")
                return True
            except json.JSONDecodeError:
                print(f"✗ 响应不是有效的JSON")
                print(f"响应内容: {response.text}")
                
            return True
        else:
            print(f"✗ 前端代理访问失败！状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError as e:
        print(f"✗ 连接错误: {e}")
        return False
    except Exception as e:
        print(f"✗ 其他错误: {e}")
        return False

if __name__ == "__main__":
    print("开始测试前端服务器的代理功能...")
    test_proxy_functionality()