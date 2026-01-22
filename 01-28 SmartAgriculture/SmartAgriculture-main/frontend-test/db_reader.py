import sqlite3
import datetime
import os

class DBSensorDataReader:
    """独立的数据库传感器数据读取器"""
    
    def __init__(self, db_path=None):
        """初始化数据库连接
        
        Args:
            db_path: 数据库文件路径，默认使用smartalg目录下的数据库
        """
        if db_path is None:
            # 默认使用smartalg目录下的数据库
            smartalg_dir = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), 
                '..', 'smartalg', 'dbfile', 'sa.db'
            )
            self.db_path = smartalg_dir
        else:
            self.db_path = db_path
        
        self.conn = None
    
    def connect(self):
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # 使查询结果可以通过列名访问
            return True
        except sqlite3.Error as e:
            print(f"连接数据库失败: {e}")
            return False
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def get_history_sensordata(self, greenhouse_id, start_time, end_time):
        """获取指定时间范围内的历史传感器数据
        
        Args:
            greenhouse_id: 大棚ID
            start_time: 开始时间，格式为YYYY-MM-DD HH:MM
            end_time: 结束时间，格式为YYYY-MM-DD HH:MM
            
        Returns:
            list: 传感器数据列表，每个元素是字典格式
        """
        if not self.conn:
            if not self.connect():
                return []
        
        try:
            cursor = self.conn.cursor()
            
            # 执行查询
            query = """
                SELECT * FROM t_sensordata 
                WHERE greenhouse_id = ? 
                AND dt BETWEEN ? AND ? 
                ORDER BY dt ASC
            """
            cursor.execute(query, (greenhouse_id, start_time, end_time))
            
            # 获取查询结果
            rows = cursor.fetchall()
            
            # 转换为字典列表
            result = []
            for row in rows:
                result.append({
                    'id': row['id'],
                    'greenhouse_id': row['greenhouse_id'],
                    'carbon_dioxide': row['carbon_dioxide'],
                    'air_temperature': row['air_temperature'],
                    'air_moisture': row['air_moisture'],
                    'light_intensity': row['light_intensity'],
                    'soil_temperature': row['soil_temperature'],
                    'soil_moisture': row['soil_moisture'],
                    'dt': row['dt']
                })
            
            return result
            
        except sqlite3.Error as e:
            print(f"查询数据库失败: {e}")
            return []
    
    def get_latest_sensordata(self, greenhouse_id, limit=20):
        """获取最新的传感器数据
        
        Args:
            greenhouse_id: 大棚ID
            limit: 返回数据的数量，默认20条
            
        Returns:
            list: 最新的传感器数据列表
        """
        if not self.conn:
            if not self.connect():
                return []
        
        try:
            cursor = self.conn.cursor()
            
            # 执行查询
            query = """
                SELECT * FROM t_sensordata 
                WHERE greenhouse_id = ? 
                ORDER BY dt DESC 
                LIMIT ?
            """
            cursor.execute(query, (greenhouse_id, limit))
            
            # 获取查询结果
            rows = cursor.fetchall()
            
            # 转换为字典列表并按时间正序排列
            result = []
            for row in rows:
                result.append({
                    'id': row['id'],
                    'greenhouse_id': row['greenhouse_id'],
                    'carbon_dioxide': row['carbon_dioxide'],
                    'air_temperature': row['air_temperature'],
                    'air_moisture': row['air_moisture'],
                    'light_intensity': row['light_intensity'],
                    'soil_temperature': row['soil_temperature'],
                    'soil_moisture': row['soil_moisture'],
                    'dt': row['dt']
                })
            
            # 按时间正序排列
            result.sort(key=lambda x: x['dt'])
            
            return result
            
        except sqlite3.Error as e:
            print(f"查询数据库失败: {e}")
            return []
    
    def get_all_greenhouses(self):
        """获取所有大棚信息
        
        Returns:
            list: 大棚信息列表
        """
        if not self.conn:
            if not self.connect():
                return []
        
        try:
            cursor = self.conn.cursor()
            
            # 执行查询
            query = "SELECT * FROM t_greenhouse ORDER BY id ASC"
            cursor.execute(query)
            
            # 获取查询结果
            rows = cursor.fetchall()
            
            # 转换为字典列表
            result = []
            for row in rows:
                result.append({
                    'id': row['id'],
                    'name': row['name']
                })
            
            return result
            
        except sqlite3.Error as e:
            print(f"查询数据库失败: {e}")
            return []

    def get_sensor_types(self):
        """获取所有传感器类型
        
        Returns:
            list: 传感器类型列表
        """
        if not self.conn:
            if not self.connect():
                return []
        
        try:
            cursor = self.conn.cursor()
            
            # 执行查询
            query = "SELECT DISTINCT sensor_type FROM t_sensor ORDER BY sensor_type ASC"
            cursor.execute(query)
            
            # 获取查询结果
            rows = cursor.fetchall()
            
            # 转换为列表
            result = [row['sensor_type'] for row in rows]
            
            return result
            
        except sqlite3.Error as e:
            print(f"查询数据库失败: {e}")
            return []

# 测试代码
if __name__ == "__main__":
    # 创建数据库读取器实例
    reader = DBSensorDataReader()
    
    # 连接数据库
    if reader.connect():
        print("成功连接到数据库")
        
        # 获取所有大棚信息
        greenhouses = reader.get_all_greenhouses()
        print(f"\n大棚列表: {greenhouses}")
        
        # 获取传感器类型
        sensor_types = reader.get_sensor_types()
        print(f"\n传感器类型: {sensor_types}")
        
        # 获取最新传感器数据
        latest_data = reader.get_latest_sensordata(1, 5)
        print(f"\n最新5条传感器数据:")
        for data in latest_data:
            print(f"时间: {data['dt']}, 温度: {data['air_temperature']}°C, 湿度: {data['air_moisture']}%")
        
        # 获取指定时间范围的历史数据
        start_time = "2024-01-01 00:00:00"
        end_time = "2024-01-02 00:00:00"
        history_data = reader.get_history_sensordata(1, start_time, end_time)
        print(f"\n{start_time} 到 {end_time} 的历史数据数量: {len(history_data)}")
        
        # 断开数据库连接
        reader.disconnect()
        print("\n已关闭数据库连接")
    else:
        print("无法连接到数据库")
