# 使用Flask测试客户端直接测试API，避免网络问题

import sys
import os
import datetime

# 添加项目根目录到Python路径
sys.path.append('C:\\Users\\Lynlane\\Documents\\_Programmes\\2025\\25-python-homework\\01-28 SmartAgriculture\\SmartAgriculture-main\\smartalg')

# 导入Flask应用和相关模块
from flask_models import app
from sensor_data import history_sensordata


def test_history_sensordata_direct():
    """使用Flask测试客户端直接测试history_sensordata函数"""
    print("\n" + "="*50)
    print("====== 使用Flask测试客户端测试 ======")
    print("="*50)
    
    # 获取当前时间
    now = datetime.datetime.now()
    
    # 构造请求参数
    start_date = (now - datetime.timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    end_date = (now + datetime.timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    
    test_data = {
        "greenhouse_id": 1,
        "start_date": start_date,
        "end_date": end_date,
        "show_predict": True,
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    print(f"测试参数：")
    print(f"  大棚ID: {test_data['greenhouse_id']}")
    print(f"  开始时间: {start_date}")
    print(f"  结束时间: {end_date}")
    print(f"  预测开关: {test_data['show_predict']}")
    print(f"  平滑算法: {test_data['smooth_method']}")
    
    # 创建测试客户端
    client = app.test_client()
    
    try:
        # 发送POST请求
        response = client.post(
            '/api/sensordata/history',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"\n响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        # 检查响应内容
        response_text = response.get_data(as_text=True)
        print(f"\n响应内容:")
        print(response_text)
        
        # 尝试解析JSON
        try:
            response_json = response.get_json()
            print(f"\n响应JSON:")
            print(response_json)
            
            if response_json.get('code') == 200:
                print("\n✅ 测试通过！API返回成功响应")
            else:
                print(f"\n❌ 测试失败：API返回错误码 {response_json.get('code')}")
                print(f"错误信息: {response_json.get('message')}")
                
        except Exception as e:
            print(f"\n❌ JSON解析错误：{str(e)}")
            print("响应不是有效的JSON格式")
            
    except Exception as e:
        print(f"\n❌ 测试过程中发生未知错误")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*50)
    print("====== 测试结束 ======")
    print("="*50)


if __name__ == "__main__":
    test_history_sensordata_direct()
