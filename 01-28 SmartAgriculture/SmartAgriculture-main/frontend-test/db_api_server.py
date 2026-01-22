from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import datetime
from db_reader import DBSensorDataReader

class DBAPIHandler(BaseHTTPRequestHandler):
    """数据库API请求处理器"""
    
    def __init__(self, *args, **kwargs):
        self.db_reader = DBSensorDataReader()
        super().__init__(*args, **kwargs)
    
    def _set_response(self, status_code=200, content_type='application/json'):
        """设置HTTP响应头"""
        self.send_response(status_code)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')  # 允许跨域
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        """处理OPTIONS请求"""
        self._set_response(200)
    
    def do_GET(self):
        """处理GET请求"""
        parsed_path = urllib.parse.urlparse(self.path)
        query_params = urllib.parse.parse_qs(parsed_path.query)
        
        # 处理获取大棚列表请求
        if parsed_path.path == '/api/greenhouses':
            self._set_response()
            
            if self.db_reader.connect():
                greenhouses = self.db_reader.get_all_greenhouses()
                self.db_reader.disconnect()
                
                response = {
                    'status': 200,
                    'msg': '成功',
                    'data': greenhouses
                }
            else:
                response = {
                    'status': 500,
                    'msg': '连接数据库失败',
                    'data': []
                }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
        # 处理获取传感器类型请求
        elif parsed_path.path == '/api/sensor_types':
            self._set_response()
            
            if self.db_reader.connect():
                sensor_types = self.db_reader.get_sensor_types()
                self.db_reader.disconnect()
                
                response = {
                    'status': 200,
                    'msg': '成功',
                    'data': sensor_types
                }
            else:
                response = {
                    'status': 500,
                    'msg': '连接数据库失败',
                    'data': []
                }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
        else:
            self._set_response(404)
            self.wfile.write(json.dumps({'status': 404, 'msg': 'API不存在'}).encode('utf-8'))
    
    def do_POST(self):
        """处理POST请求"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        # 处理获取历史数据请求
        if self.path == '/api/history_data':
            self._set_response()
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                
                # 验证参数
                greenhouse_id = data.get('greenhouse_id', 1)
                start_time = data.get('start_time', '')
                end_time = data.get('end_time', '')
                
                if not start_time or not end_time:
                    response = {
                        'status': 400,
                        'msg': '缺少必要参数',
                        'data': []
                    }
                    self.wfile.write(json.dumps(response).encode('utf-8'))
                    return
                
                # 查询数据库
                if self.db_reader.connect():
                    history_data = self.db_reader.get_history_sensordata(
                        greenhouse_id, start_time, end_time
                    )
                    self.db_reader.disconnect()
                    
                    # 转换数据格式为前端所需格式
                    chart_data = self._convert_to_chart_data(history_data)
                    
                    response = {
                        'status': 200,
                        'msg': '成功',
                        'data': chart_data
                    }
                else:
                    response = {
                        'status': 500,
                        'msg': '连接数据库失败',
                        'data': []
                    }
                
            except json.JSONDecodeError:
                response = {
                    'status': 400,
                    'msg': '无效的JSON格式',
                    'data': []
                }
            except Exception as e:
                response = {
                    'status': 500,
                    'msg': f'服务器内部错误: {str(e)}',
                    'data': []
                }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
        # 处理获取最新数据请求
        elif self.path == '/api/latest_data':
            self._set_response()
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                
                # 验证参数
                greenhouse_id = data.get('greenhouse_id', 1)
                limit = data.get('limit', 20)
                
                # 查询数据库
                if self.db_reader.connect():
                    latest_data = self.db_reader.get_latest_sensordata(
                        greenhouse_id, limit
                    )
                    self.db_reader.disconnect()
                    
                    # 转换数据格式为前端所需格式
                    chart_data = self._convert_to_chart_data(latest_data)
                    
                    response = {
                        'status': 200,
                        'msg': '成功',
                        'data': chart_data
                    }
                else:
                    response = {
                        'status': 500,
                        'msg': '连接数据库失败',
                        'data': []
                    }
                
            except json.JSONDecodeError:
                response = {
                    'status': 400,
                    'msg': '无效的JSON格式',
                    'data': []
                }
            except Exception as e:
                response = {
                    'status': 500,
                    'msg': f'服务器内部错误: {str(e)}',
                    'data': []
                }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
        else:
            self._set_response(404)
            self.wfile.write(json.dumps({'status': 404, 'msg': 'API不存在'}).encode('utf-8'))
    
    def _convert_to_chart_data(self, sensor_data):
        """将数据库查询结果转换为图表所需格式
        
        Args:
            sensor_data: 传感器数据列表
            
        Returns:
            dict: 图表数据格式
        """
        chart_data = {
            'chat1': {  # 空气温度
                'columns': ['日期', '空气温度'],
                'rows': []
            },
            'chat2': {  # 空气湿度
                'columns': ['日期', '空气湿度'],
                'rows': []
            },
            'chat3': {  # 二氧化碳浓度
                'columns': ['日期', '二氧化碳浓度'],
                'rows': []
            },
            'chat4': {  # 光照强度
                'columns': ['日期', '光照度'],
                'rows': []
            },
            'chat5': {  # 土壤温度
                'columns': ['日期', '土壤温度'],
                'rows': []
            },
            'chat6': {  # 土壤湿度
                'columns': ['日期', '土壤湿度'],
                'rows': []
            }
        }
        
        # 填充数据
        for data in sensor_data:
            dt = data['dt']
            
            # 空气温度
            chart_data['chat1']['rows'].append({
                '日期': dt,
                '空气温度': data['air_temperature']
            })
            
            # 空气湿度
            chart_data['chat2']['rows'].append({
                '日期': dt,
                '空气湿度': data['air_moisture']
            })
            
            # 二氧化碳浓度
            chart_data['chat3']['rows'].append({
                '日期': dt,
                '二氧化碳浓度': data['carbon_dioxide']
            })
            
            # 光照强度
            chart_data['chat4']['rows'].append({
                '日期': dt,
                '光照度': data['light_intensity']
            })
            
            # 土壤温度
            chart_data['chat5']['rows'].append({
                '日期': dt,
                '土壤温度': data['soil_temperature']
            })
            
            # 土壤湿度
            chart_data['chat6']['rows'].append({
                '日期': dt,
                '土壤湿度': data['soil_moisture']
            })
        
        return chart_data

def run_server(port=8001):
    """启动数据库API服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, DBAPIHandler)
    print(f"数据库API服务器启动，监听端口 {port}...")
    print(f"API地址: http://localhost:{port}")
    print(f"- GET /api/greenhouses 获取大棚列表")
    print(f"- GET /api/sensor_types 获取传感器类型")
    print(f"- POST /api/history_data 获取历史数据")
    print(f"- POST /api/latest_data 获取最新数据")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    
    httpd.server_close()
    print("\n数据库API服务器已关闭")

if __name__ == '__main__':
    run_server()
