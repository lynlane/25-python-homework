import requests
import json
import datetime

# 测试历史数据API，时间范围超过数据库最新时间时的预测功能

def test_history_sensordata_prediction():
    """测试历史数据API，当时间范围超过数据库最新时间时，验证是否能正确返回带预测的数据"""
    print("\n" + "="*50)
    print("====== 测试历史数据API预测功能 ======")
    print("="*50)
    
    # API端点
    url = "http://localhost:54311/api/sensordata/history"
    
    # 获取当前时间
    now = datetime.datetime.now()
    
    # 构造请求参数
    # 开始时间：24小时前
    start_date = (now - datetime.timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    # 结束时间：24小时后（超过当前时间，应该触发预测）
    end_date = (now + datetime.timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    
    payload = {
        "greenhouse_id": 1,
        "start_date": start_date,
        "end_date": end_date,
        "show_predict": True,
        "smooth_method": "median",
        "smooth_params": {}
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"测试参数：")
    print(f"  URL: {url}")
    print(f"  大棚ID: {payload['greenhouse_id']}")
    print(f"  开始时间: {start_date}")
    print(f"  结束时间: {end_date}")
    print(f"  预测开关: {payload['show_predict']}")
    print(f"  平滑算法: {payload['smooth_method']}")
    
    try:
        # 发送请求
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        print(f"\n请求发送成功")
        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        # 检查响应内容类型
        content_type = response.headers.get('Content-Type', '')
        if 'application/json' in content_type:
            # 解析JSON响应
            response_json = response.json()
            print(f"\n响应JSON:")
            print(json.dumps(response_json, indent=2, ensure_ascii=False))
            
            # 检查响应是否成功
            if response_json.get('code') == 200:
                print("\n✅ 测试通过！API返回成功响应")
                
                # 检查数据是否存在
                data = response_json.get('data', {})
                if data:
                    print(f"\n📊 返回数据包含以下图表:")
                    for chart_name, chart_data in data.items():
                        rows = chart_data.get('rows', [])
                        print(f"  - {chart_name}: {len(rows)} 条数据")
                        if rows:
                            # 显示第一条和最后一条数据的时间
                            first_time = rows[0]["日期"] if rows[0] else "无"
                            last_time = rows[-1]["日期"] if rows[-1] else "无"
                            print(f"    时间范围: {first_time} 至 {last_time}")
                            
                            # 显示真实数据和预测数据的分界点
                            print(f"    数据示例:")
                            print(f"    第一条数据: {rows[0]}")
                            print(f"    中间数据: {rows[len(rows)//2]}")
                            print(f"    最后一条数据: {rows[-1]}")
                            
                            # 检查非预测字段的预测数据部分
                            if chart_name in ['chat3', 'chat5', 'chat6']:  # 非预测字段
                                print(f"    非预测字段{chart_name}的预测数据检查:")
                                # 找到预测数据部分
                                for row in rows[::-1]:  # 从后往前找
                                    if row[chart_data['columns'][1]] is None:  # 原始值为None，表示是预测数据
                                        print(f"      预测数据示例: {row}")
                                        break
                else:
                    print("\n⚠️  警告：返回数据为空")
            else:
                print(f"\n❌ 测试失败：API返回错误码 {response_json.get('code')}")
                print(f"错误信息: {response_json.get('message')}")
        else:
            print(f"\n❌ 测试失败：响应不是JSON格式")
            print(f"响应内容类型: {content_type}")
            print(f"响应内容: {response.text[:500]}...")  # 只显示前500个字符
            
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ 连接错误：无法连接到服务器")
        print(f"错误信息: {str(e)}")
        print("请确保后端服务器正在运行，端口为54311")
    except json.JSONDecodeError as e:
        print(f"\n❌ JSON解析错误：响应不是有效的JSON格式")
        print(f"错误信息: {str(e)}")
    except Exception as e:
        print(f"\n❌ 测试过程中发生未知错误")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
    
    print("\n" + "="*50)
    print("====== 测试结束 ======")
    print("="*50)

if __name__ == "__main__":
    test_history_sensordata_prediction()
