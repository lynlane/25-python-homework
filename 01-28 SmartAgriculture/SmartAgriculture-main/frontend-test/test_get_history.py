#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试get_history_sensordata函数的脚本
"""

import requests
import json
import datetime

def test_get_history():
    """测试获取历史数据"""
    print("=== 测试get_history_sensordata函数 ===")
    
    # 构建测试数据
    current_time = datetime.datetime.now()
    start_time = current_time - datetime.timedelta(hours=1)
    end_time = current_time
    
    # 格式化时间为YYYY-MM-DD HH:MM格式
    start_str = start_time.strftime("%Y-%m-%d %H:%M")
    end_str = end_time.strftime("%Y-%m-%d %H:%M")
    
    print(f"\n测试参数：")
    print(f"开始时间：{start_str}")
    print(f"结束时间：{end_str}")
    print(f"大棚ID：1")
    
    # 构造请求数据
    payload = {
        "greenhouse_id": 1,
        "start_date": start_str,
        "end_date": end_str,
        "show_predict": False,  # 先关闭预测
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    # 发送请求
    url = "http://localhost:54311/api/sensordata/history"
    print(f"\n发送请求到：{url}")
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        
        print(f"\n响应状态码：{response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"响应数据：")
            print(f"  状态码：{data.get('code')}")
            print(f"  消息：{data.get('message')}")
            print(f"  当前时间：{data.get('current_time')}")
            
            # 检查数据部分
            if 'data' in data:
                charts = data['data']
                print(f"  图表数量：{len(charts)}")
                
                # 检查每个图表的数据
                for chart_key, chart_data in charts.items():
                    print(f"\n  {chart_key}数据：")
                    print(f"    列名：{chart_data.get('columns')}")
                    print(f"    数据行数：{len(chart_data.get('rows', []))}")
                    
                    # 显示前3行数据
                    if chart_data.get('rows'):
                        print(f"    前3行数据：")
                        for i, row in enumerate(chart_data['rows'][:3]):
                            print(f"      第{i+1}行：{row}")
            
            print(f"\n=== 测试成功！获取历史数据成功 ===")
            return True
        else:
            print(f"\n=== 测试失败！响应状态码不是200 ===")
            print(f"响应内容：{response.text}")
            return False
            
    except Exception as e:
        print(f"\n=== 测试失败！发生异常 ===")
        print(f"异常信息：{str(e)}")
        return False

if __name__ == "__main__":
    test_get_history()
