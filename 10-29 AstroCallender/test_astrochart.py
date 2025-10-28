#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AstroChart 测试程序

这个程序演示了如何使用AstroChart模块绘制天象和行运星象。
"""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QGroupBox, QLabel, QCheckBox, QSpinBox, QGridLayout, QSplitter
from PyQt5.QtCore import Qt
from AstroChart import AstroChart

class TestAstroChartApp(QMainWindow):
    """测试应用程序主窗口"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.create_test_data()
    
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口标题和大小
        self.setWindowTitle("AstroChart 测试")
        self.resize(1000, 800)
        
        # 创建主布局
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        
        # 创建控制面板
        control_panel = self.create_control_panel()
        
        # 创建图表显示区域
        self.chart_widget = QWidget()
        chart_layout = QVBoxLayout(self.chart_widget)
        
        # 创建星盘图表组件
        self.chart = AstroChart(parent=self.chart_widget)
        chart_layout.addWidget(self.chart)
        
        # 创建分割器，允许调整控制面板和图表区域的大小
        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(control_panel)
        splitter.addWidget(self.chart_widget)
        
        # 设置初始大小比例
        splitter.setSizes([200, 600])
        
        # 添加分割器到主布局
        main_layout.addWidget(splitter)
        
        # 设置主窗口的中心部件
        self.setCentralWidget(main_widget)
    
    def create_control_panel(self):
        """创建控制面板"""
        panel = QGroupBox("控制选项")
        layout = QGridLayout(panel)
        
        # 单星盘/行运盘切换
        self.show_transits_check = QCheckBox("显示行运盘")
        self.show_transits_check.setChecked(True)
        self.show_transits_check.stateChanged.connect(self.on_show_transits_changed)
        layout.addWidget(self.show_transits_check, 0, 0, 1, 2)
        
        # 相位显示设置
        self.show_aspects_check = QCheckBox("显示相位")
        self.show_aspects_check.setChecked(True)
        self.show_aspects_check.stateChanged.connect(self.on_aspect_settings_changed)
        layout.addWidget(self.show_aspects_check, 1, 0)
        
        # 相位容许度设置
        layout.addWidget(QLabel("相位容许度:"), 1, 1)
        self.aspect_orb_spin = QSpinBox()
        self.aspect_orb_spin.setRange(1, 10)
        self.aspect_orb_spin.setValue(5)
        self.aspect_orb_spin.valueChanged.connect(self.on_aspect_settings_changed)
        layout.addWidget(self.aspect_orb_spin, 1, 2)
        layout.addWidget(QLabel("度"), 1, 3)
        
        # 更新按钮
        update_button = QPushButton("更新图表")
        update_button.clicked.connect(self.update_chart)
        layout.addWidget(update_button, 2, 0, 1, 4)
        
        return panel
    
    def create_test_data(self):
        """创建测试数据"""
        # 本命盘数据
        self.radix_data = {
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
        self.transit_data = {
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
        
        # 初始更新图表
        self.update_chart()
    
    def update_chart(self):
        """更新图表显示"""
        if self.show_transits_check.isChecked():
            self.chart.set_data(self.radix_data, self.transit_data)
        else:
            self.chart.set_data(self.radix_data, None)
        
        self.on_aspect_settings_changed()
    
    def on_show_transits_changed(self):
        """行运盘显示切换槽函数"""
        self.update_chart()
    
    def on_aspect_settings_changed(self):
        """相位设置改变槽函数"""
        enabled = self.show_aspects_check.isChecked()
        orb = self.aspect_orb_spin.value()
        self.chart.set_aspect_settings(enabled, orb)

if __name__ == "__main__":
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = TestAstroChartApp()
    window.show()
    
    # 运行应用程序主循环
    sys.exit(app.exec_())