#!/usr/bin/env python3
"""
测试主后端API访问脚本
"""

import requests
import time

# API测试URL
api_url = "http://localhost:54311/api"

def test_api_access():
    """测试API访问"""
    print(f"测试API访问: {api_url}")
    
    try:
        # 发送GET请求
        response = requests.get(api_url, timeout=10)
        
        # 检查响应状态码
        if response.status_code == 200:
            print(f"✓ API访问成功！状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return True
        else:
            print(f"✗ API访问失败！状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError as e:
        print(f"✗ 连接错误: {e}")
        print("可能的原因:")
        print("1. 服务器未启动")
        print("2. 防火墙阻止了连接")
        print("3. 服务器绑定到了不同的地址或端口")
        return False
    except requests.exceptions.Timeout as e:
        print(f"✗ 请求超时: {e}")
        return False
    except Exception as e:
        print(f"✗ 其他错误: {e}")
        return False

if __name__ == "__main__":
    print("开始测试主后端API访问...")
    test_api_access()