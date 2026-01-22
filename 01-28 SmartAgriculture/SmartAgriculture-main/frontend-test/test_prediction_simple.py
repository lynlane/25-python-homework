#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试带预测的历史数据API的脚本
"""

import requests
import json
import datetime

def test_prediction_simple():
    """测试带预测的历史数据API"""
    print("=== 测试带预测的历史数据API ===")
    
    # 构建测试数据
    current_time = datetime.datetime.now()
    start_time = current_time - datetime.timedelta(hours=1)
    end_time = current_time + datetime.timedelta(hours=1)  # 结束时间设置为未来1小时，触发预测
    
    # 格式化时间为YYYY-MM-DD HH:MM格式
    start_str = start_time.strftime("%Y-%m-%d %H:%M")
    end_str = end_time.strftime("%Y-%m-%d %H:%M")
    
    print(f"\n测试参数：")
    print(f"开始时间：{start_str}")
    print(f"结束时间：{end_str}")
    print(f"大棚ID：1")
    print(f"预测开关：true")
    print(f"平滑算法：median")
    
    # 构造请求数据
    payload = {
        "greenhouse_id": 1,
        "start_date": start_str,
        "end_date": end_str,
        "show_predict": True,
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    # 发送请求
    url = "http://localhost:54311/api/sensordata/history"
    print(f"\n发送请求到：{url}")
    print(f"请求体：{json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        
        print(f"\n响应状态码：{response.status_code}")
        print(f"响应头：")
        for key, value in response.headers.items():
            print(f"  {key}: {value}")
        
        print(f"\n响应内容：")
        print(response.text)
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n响应JSON数据：")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return True
        else:
            return False
            
    except Exception as e:
        print(f"\n=== 测试失败！发生异常 ===")
        print(f"异常类型：{type(e).__name__}")
        print(f"异常信息：{str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_prediction_simple()
