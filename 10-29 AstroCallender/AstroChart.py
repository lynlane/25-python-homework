#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AstroChart - 天象与行运盘绘制模块

该模块提供了一个基于PyQt5的天象图表绘制组件，支持绘制单星盘和行运盘（双星盘）。

使用说明：
1. 单星盘模式：
   - 创建AstroChart对象时，只需提供一个星盘数据字典
   - 数据格式: {"planets": [{"name": "太阳", "longitude": 120.5, "retrograde": False}, ...], 
                "houses": [{"number": 1, "longitude": 30.2}, ...],
                "ascendant": 30.2, "midheaven": 120.5}

2. 行运盘模式：
   - 创建AstroChart对象时，提供两个星盘数据字典
   - 内圈显示第一个星盘数据，外圈显示第二个星盘数据（行运星盘）

3. 调用示例：
   import sys
   from PyQt5.QtWidgets import QApplication, QMainWindow
   from AstroChart import AstroChart

   app = QApplication(sys.argv)
   main_window = QMainWindow()
   
   # 准备星盘数据
   radix_data = {
       "planets": [
           {"name": "太阳", "longitude": 120.5, "retrograde": False},
           {"name": "月亮", "longitude": 45.2, "retrograde": False},
           {"name": "水星", "longitude": 110.3, "retrograde": True},
           # 添加更多行星...
       ],
       "houses": [
           {"number": 1, "longitude": 30.2},
           {"number": 2, "longitude": 60.5},
           # 添加更多宫位...
       ],
       "ascendant": 30.2,
       "midheaven": 120.5
   }
   
   transit_data = {
       "planets": [
           {"name": "太阳", "longitude": 125.3, "retrograde": False},
           # 添加更多行运行星...
       ]
   }
   
   # 创建星盘图表组件
   chart = AstroChart(radix_data, transit_data, main_window)
   main_window.setCentralWidget(chart)
   main_window.resize(800, 800)
   main_window.show()
   
   sys.exit(app.exec_())

"""

import sys
import math
from PyQt5.QtWidgets import QWidget, QApplication
from PyQt5.QtGui import QPainter, QPen, QBrush, QFont, QColor, QPainterPath
from PyQt5.QtCore import Qt, QPointF

class AstroChart(QWidget):
    """天象图表组件类，用于绘制星盘和行运盘"""
    
    # 星座名称和符号
    SIGNS = [
        {"name": "白羊座", "symbol": "♈"},
        {"name": "金牛座", "symbol": "♉"},
        {"name": "双子座", "symbol": "♊"},
        {"name": "巨蟹座", "symbol": "♋"},
        {"name": "狮子座", "symbol": "♌"},
        {"name": "处女座", "symbol": "♍"},
        {"name": "天秤座", "symbol": "♎"},
        {"name": "天蝎座", "symbol": "♏"},
        {"name": "射手座", "symbol": "♐"},
        {"name": "摩羯座", "symbol": "♑"},
        {"name": "水瓶座", "symbol": "♒"},
        {"name": "双鱼座", "symbol": "♓"}
    ]
    
    # 行星符号映射
    PLANET_SYMBOLS = {
        "太阳": "☉", "月亮": "☽", "水星": "☿", "金星": "♀", 
        "火星": "♂", "木星": "♃", "土星": "♄", "天王星": "♅", 
        "海王星": "♆", "冥王星": "♇", "北交点": "☊", "南交点": "☋"
    }
    
    # 相位角度和颜色（使用高对比度颜色）
    ASPECTS = [
        {"angle": 0, "name": "合相", "color": QColor(255, 0, 0)},
        {"angle": 60, "name": "六分相", "color": QColor(0, 150, 0)},
        {"angle": 90, "name": "四分相", "color": QColor(200, 0, 0)},
        {"angle": 120, "name": "三分相", "color": QColor(0, 0, 200)},
        {"angle": 180, "name": "对分相", "color": QColor(150, 0, 150)}
    ]
    
    def __init__(self, radix_data=None, transit_data=None, parent=None):
        """
        初始化星盘图表组件
        
        参数:
        radix_data: 本命盘数据字典，包含行星、宫位等信息
        transit_data: 行运盘数据字典，包含行运行星信息
        parent: 父控件
        """
        super().__init__(parent)
        self.radix_data = radix_data or {}
        self.transit_data = transit_data or {}
        self.has_transits = bool(transit_data)
        
        # 设置默认大小和背景色
        self.setMinimumSize(200, 200)
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), QColor(255, 255, 255))
        self.setPalette(palette)
        
        # 相位配置
        self.aspect_enabled = True
        self.aspect_orb = 3.0  # 相位容许度
    
    def set_data(self, radix_data=None, transit_data=None):
        """
        更新星盘数据
        
        参数:
        radix_data: 本命盘数据字典
        transit_data: 行运盘数据字典
        """
        if radix_data:
            self.radix_data = radix_data
        if transit_data:
            self.transit_data = transit_data
            self.has_transits = True
        else:
            self.has_transits = False
        self.update()  # 触发重绘
    
    def set_aspect_settings(self, enabled=True, orb=5.0):
        """
        设置相位显示参数
        
        参数:
        enabled: 是否显示相位
        orb: 相位容许度（度）
        """
        self.aspect_enabled = enabled
        self.aspect_orb = orb
        self.update()
    
    def paintEvent(self, event):
        """绘制事件处理函数"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)  # 启用抗锯齿
        
        # 获取绘制区域的中心和最大半径
        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2
        max_radius = min(width, height) // 2 - 20
        
        # 设置字体
        painter.setFont(QFont("SimHei", 10))
        
        # 绘制背景
        painter.fillRect(event.rect(), Qt.white)
        
        # 计算半径配置
        if self.has_transits:
            # 行运盘模式：内圈为本命盘，外圈为行运盘
            outer_radius = max_radius
            middle_radius = max_radius * 0.7
            inner_radius = max_radius * 0.4
        else:
            # 单星盘模式
            outer_radius = max_radius
            middle_radius = max_radius * 0.8
            inner_radius = max_radius * 0.5
        
        # 绘制星座和度数刻度
        self._draw_zodiac(painter, center_x, center_y, outer_radius)
        
        # 绘制宫位
        if "houses" in self.radix_data:
            self._draw_houses(painter, center_x, center_y, inner_radius, middle_radius)
        
        # 绘制行星
        if self.has_transits:
            # 绘制本命盘行星（内圈）
            if "planets" in self.radix_data:
                self._draw_planets(painter, center_x, center_y, inner_radius, middle_radius, 
                                  self.radix_data["planets"], False)
            # 绘制行运盘行星（外圈）
            if "planets" in self.transit_data:
                self._draw_planets(painter, center_x, center_y, middle_radius, outer_radius, 
                                  self.transit_data["planets"], True)
        else:
            # 绘制单星盘行星
            if "planets" in self.radix_data:
                self._draw_planets(painter, center_x, center_y, inner_radius, outer_radius, 
                                  self.radix_data["planets"], False)
        
        # 绘制上升点和中天
        if "ascendant" in self.radix_data:
            self._draw_point(painter, center_x, center_y, outer_radius, 
                            self.radix_data["ascendant"], "上升", QColor(255, 0, 0))
        if "midheaven" in self.radix_data:
            self._draw_point(painter, center_x, center_y, outer_radius, 
                            self.radix_data["midheaven"], "中天", QColor(0, 0, 255))
        
        # 绘制相位
        if self.aspect_enabled:
            if self.has_transits:
                # 绘制本命盘内部相位
                if "planets" in self.radix_data:
                    self._draw_aspects(painter, center_x, center_y, 
                                     (inner_radius + middle_radius) / 2, 
                                     self.radix_data["planets"])
                # 绘制行运盘内部相位
                if "planets" in self.transit_data:
                    self._draw_aspects(painter, center_x, center_y, 
                                     (middle_radius + outer_radius) / 2, 
                                     self.transit_data["planets"])
                # 绘制本命-行运相位
                if "planets" in self.radix_data and "planets" in self.transit_data:
                    self._draw_transit_aspects(painter, center_x, center_y, 
                                             middle_radius, 
                                             self.radix_data["planets"], 
                                             self.transit_data["planets"])
            else:
                # 绘制单星盘相位
                if "planets" in self.radix_data:
                    self._draw_aspects(painter, center_x, center_y, 
                                     (inner_radius + outer_radius) / 2, 
                                     self.radix_data["planets"])
    
    def _deg_to_rad(self, degrees):
        """角度转弧度，考虑天文坐标系（逆时针，0度在东方）"""
        # 将360度转换为2π弧度，并调整起始点（0度在东方，向上为正）
        return math.radians(90 - degrees)  # 90度对应0弧度（向上）
    
    def _get_position(self, center_x, center_y, radius, degrees):
        """根据角度和半径计算位置坐标"""
        rad = self._deg_to_rad(degrees)
        x = center_x + radius * math.cos(rad)
        y = center_y - radius * math.sin(rad)
        return QPointF(x, y)
    
    def _draw_zodiac(self, painter, center_x, center_y, radius):
        """绘制黄道带和星座符号"""
        pen = QPen(Qt.black, 1)
        painter.setPen(pen)
        
        # 绘制外圈
        painter.drawEllipse(QPointF(center_x, center_y), radius, radius)
        
        # 绘制星座分隔线和符号
        for i in range(12):
            degrees = i * 30
            pos = self._get_position(center_x, center_y, radius, degrees)
            
            # 绘制分隔线
            painter.drawLine(center_x, center_y, int(pos.x()), int(pos.y()))
            
            # 绘制星座符号
            symbol_pos = self._get_position(center_x, center_y, radius + 20, degrees)
            painter.drawText(symbol_pos, self.SIGNS[i]["symbol"])
            
            # 绘制度数标记（每10度）
            for d in range(10, 30, 10):
                deg_pos = self._get_position(center_x, center_y, radius - 5, degrees + d)
                painter.drawLine(deg_pos, self._get_position(center_x, center_y, radius + 5, degrees + d))
    
    def _draw_houses(self, painter, center_x, center_y, inner_radius, outer_radius):
        """绘制宫位"""
        pen = QPen(Qt.gray, 1, Qt.DashLine)
        painter.setPen(pen)
        
        for house in self.radix_data["houses"]:
            degrees = house["longitude"]
            pos = self._get_position(center_x, center_y, outer_radius, degrees)
            
            # 绘制宫位分隔线
            painter.drawLine(center_x, center_y, int(pos.x()), int(pos.y()))
            
            # 绘制宫位数字
            house_pos = self._get_position(center_x, center_y, inner_radius * 0.8, degrees)
            painter.drawText(house_pos, str(house["number"]))
    
    def _draw_planets(self, painter, center_x, center_y, inner_radius, outer_radius, planets, is_transit):
        """绘制行星"""
        for planet in planets:
            degrees = planet["longitude"]
            # 计算行星位置半径（在内外半径之间）
            planet_radius = (inner_radius + outer_radius) / 2
            pos = self._get_position(center_x, center_y, planet_radius, degrees)
            
            # 设置行运行星为不同颜色
            if is_transit:
                painter.setPen(QPen(Qt.blue, 2))
                painter.setBrush(Qt.blue)
            else:
                painter.setPen(QPen(Qt.red, 2))
                painter.setBrush(Qt.red)
            
            # 绘制行星圆圈
            painter.drawEllipse(pos, 5, 5)
            
            # 绘制行星符号或名称
            symbol = self.PLANET_SYMBOLS.get(planet["name"], planet["name"][0])
            symbol_pos = self._get_position(center_x, center_y, planet_radius + 20, degrees)
            painter.drawText(symbol_pos, symbol)
            
            # 标记逆行行星
            if planet.get("retrograde", False):
                retro_pos = self._get_position(center_x, center_y, planet_radius - 10, degrees)
                painter.drawText(retro_pos, "R")
    
    def _draw_point(self, painter, center_x, center_y, radius, degrees, label, color):
        """绘制上升点、中天等特殊点"""
        painter.setPen(QPen(color, 2))
        painter.setBrush(color)
        
        # 绘制点
        pos = self._get_position(center_x, center_y, radius, degrees)
        painter.drawEllipse(pos, 5, 5)
        
        # 绘制标签
        label_pos = self._get_position(center_x, center_y, radius + 30, degrees)
        painter.drawText(label_pos, label)
    
    def _is_aspect(self, lon1, lon2, aspect_angle, orb):
        """检查两个天体是否形成特定相位"""
        diff = abs(lon1 - lon2)
        diff = min(diff, 360 - diff)  # 取最小角度差
        return abs(diff - aspect_angle) <= orb
    
    def _draw_aspects(self, painter, center_x, center_y, radius, planets):
        """绘制星盘内部相位"""
        for i in range(len(planets)):
            for j in range(i + 1, len(planets)):
                lon1 = planets[i]["longitude"]
                lon2 = planets[j]["longitude"]
                
                for aspect in self.ASPECTS:
                    if self._is_aspect(lon1, lon2, aspect["angle"], self.aspect_orb):
                        # 绘制相位线
                        pos1 = self._get_position(center_x, center_y, radius, lon1)
                        pos2 = self._get_position(center_x, center_y, radius, lon2)
                        
                        pen = QPen(aspect["color"], 1.5, Qt.SolidLine)
                        painter.setPen(pen)
                        painter.drawLine(pos1, pos2)
    
    def _draw_transit_aspects(self, painter, center_x, center_y, radius, radix_planets, transit_planets):
        """绘制本命-行运相位"""
        for r_planet in radix_planets:
            for t_planet in transit_planets:
                lon1 = r_planet["longitude"]
                lon2 = t_planet["longitude"]
                
                for aspect in self.ASPECTS:
                    if self._is_aspect(lon1, lon2, aspect["angle"], self.aspect_orb):
                        # 绘制相位线（使用不同样式区分）
                        pos1 = self._get_position(center_x, center_y, radius * 0.8, lon1)
                        pos2 = self._get_position(center_x, center_y, radius * 1.2, lon2)
                        
                        pen = QPen(aspect["color"], 1.5, Qt.SolidLine)
                        painter.setPen(pen)
                        painter.drawLine(pos1, pos2)

# 测试代码
if __name__ == "__main__":
    def create_test_data():
        """创建测试数据"""
        # 本命盘数据
        radix_data = {
            "planets": [
                {"name": "太阳", "longitude": 120.5, "retrograde": False},
                {"name": "月亮", "longitude": 45.2, "retrograde": False},
                {"name": "水星", "longitude": 110.3, "retrograde": True},
                {"name": "金星", "longitude": 130.8, "retrograde": False},
                {"name": "火星", "longitude": 210.5, "retrograde": False},
                {"name": "木星", "longitude": 60.2, "retrograde": False},
                {"name": "土星", "longitude": 240.7, "retrograde": False},
                {"name": "天王星", "longitude": 300.1, "retrograde": True},
                {"name": "海王星", "longitude": 270.4, "retrograde": False},
                {"name": "冥王星", "longitude": 220.6, "retrograde": True}
            ],
            "houses": [
                {"number": 1, "longitude": 30.2},
                {"number": 2, "longitude": 60.5},
                {"number": 3, "longitude": 90.1},
                {"number": 4, "longitude": 120.7},
                {"number": 5, "longitude": 150.3},
                {"number": 6, "longitude": 180.0},
                {"number": 7, "longitude": 210.5},
                {"number": 8, "longitude": 240.2},
                {"number": 9, "longitude": 270.8},
                {"number": 10, "longitude": 300.4},
                {"number": 11, "longitude": 330.1},
                {"number": 12, "longitude": 0.0}
            ],
            "ascendant": 30.2,
            "midheaven": 120.7
        }
        
        # 行运盘数据
        transit_data = {
            "planets": [
                {"name": "太阳", "longitude": 125.3, "retrograde": False},
                {"name": "月亮", "longitude": 190.8, "retrograde": False},
                {"name": "水星", "longitude": 135.2, "retrograde": False},
                {"name": "金星", "longitude": 110.5, "retrograde": True},
                {"name": "火星", "longitude": 30.1, "retrograde": False},
                {"name": "木星", "longitude": 90.4, "retrograde": False},
                {"name": "土星", "longitude": 250.3, "retrograde": False},
                {"name": "天王星", "longitude": 310.6, "retrograde": True},
                {"name": "海王星", "longitude": 280.2, "retrograde": False},
                {"name": "冥王星", "longitude": 230.5, "retrograde": True}
            ]
        }
        
        return radix_data, transit_data
    
    # 创建应用和窗口
    app = QApplication(sys.argv)
    window = QWidget()
    window.setWindowTitle("AstroChart 测试")
    window.resize(800, 800)
    
    # 创建测试数据
    radix_data, transit_data = create_test_data()
    
    # 创建星盘图表
    chart = AstroChart(radix_data, transit_data, window)
    
    # 显示窗口
    window.show()
    
    # 运行应用
    sys.exit(app.exec_())