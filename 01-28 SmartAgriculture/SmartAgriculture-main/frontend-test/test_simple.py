#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试API基本功能的脚本
"""

import requests
import json
import datetime

def test_simple_api():
    """测试API的基本功能"""
    print("=== 测试API基本功能 ===")
    
    # 测试1：测试API根路径
    print("\n测试1：测试API根路径")
    url = "http://localhost:54311/api"
    try:
        response = requests.get(url, timeout=10)
        print(f"  状态码：{response.status_code}")
        print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")
    
    # 测试2：测试大棚列表API
    print("\n测试2：测试大棚列表API")
    url = "http://localhost:54311/greenhouse/list"
    try:
        response = requests.get(url, timeout=10)
        print(f"  状态码：{response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  数据数量：{len(data.get('data', []))}")
        else:
            print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")
    
    # 测试3：测试传感器列表API
    print("\n测试3：测试传感器列表API")
    url = "http://localhost:54311/sensor/list"
    try:
        response = requests.get(url, timeout=10)
        print(f"  状态码：{response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  数据数量：{len(data.get('data', []))}")
        else:
            print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")
    
    # 测试4：测试传感器类型列表API
    print("\n测试4：测试传感器类型列表API")
    url = "http://localhost:54311/sensor/listtype"
    try:
        response = requests.get(url, timeout=10)
        print(f"  状态码：{response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  数据：{data.get('data')}")
        else:
            print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")
    
    # 测试5：测试历史数据API（不带预测）
    print("\n测试5：测试历史数据API（不带预测）")
    # 构建测试数据
    current_time = datetime.datetime.now()
    start_time = current_time - datetime.timedelta(hours=1)
    end_time = current_time
    
    # 格式化时间为YYYY-MM-DD HH:MM格式
    start_str = start_time.strftime("%Y-%m-%d %H:%M")
    end_str = end_time.strftime("%Y-%m-%d %H:%M")
    
    # 构造请求数据
    payload = {
        "greenhouse_id": 1,
        "start_date": start_str,
        "end_date": end_str,
        "show_predict": False,  # 先关闭预测
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    url = "http://localhost:54311/api/sensordata/history"
    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"  状态码：{response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  当前时间：{data.get('current_time')}")
        else:
            print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")
    
    # 测试6：测试历史数据API（带预测）
    print("\n测试6：测试历史数据API（带预测）")
    # 构建测试数据
    current_time = datetime.datetime.now()
    start_time = current_time - datetime.timedelta(hours=1)
    end_time = current_time + datetime.timedelta(hours=1)  # 结束时间设置为未来1小时，触发预测
    
    # 格式化时间为YYYY-MM-DD HH:MM格式
    start_str = start_time.strftime("%Y-%m-%d %H:%M")
    end_str = end_time.strftime("%Y-%m-%d %H:%M")
    
    # 构造请求数据
    payload = {
        "greenhouse_id": 1,
        "start_date": start_str,
        "end_date": end_str,
        "show_predict": True,  # 启用预测
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    url = "http://localhost:54311/api/sensordata/history"
    try:
        response = requests.post(url, json=payload, timeout=30)
        print(f"  状态码：{response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  当前时间：{data.get('current_time')}")
            # 检查数据部分
            if 'data' in data:
                charts = data['data']
                print(f"  图表数量：{len(charts)}")
                # 检查第一个图表的数据
                first_chart = list(charts.values())[0]
                print(f"  第一个图表列名：{first_chart.get('columns')}")
                print(f"  第一个图表数据行数：{len(first_chart.get('rows', []))}")
        else:
            print(f"  响应：{response.text}")
    except Exception as e:
        print(f"  错误：{str(e)}")

if __name__ == "__main__":
    test_simple_api()
