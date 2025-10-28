#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AstroCalculate 和 AstroChart 结合演示程序

这个程序演示了如何使用 AstroCalculate 后端计算模块生成天文数据，
并使用 AstroChart 前端组件绘制星盘和行运盘。

"""

import sys
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                            QPushButton, QComboBox, QGroupBox, QGridLayout, QCheckBox, QDoubleSpinBox,
                            QMessageBox, QSplitter)
from PyQt5.QtCore import Qt

# 导入我们的天文计算和图表模块
from AstroCalculate import AstroCalculator
from AstroChart import AstroChart

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AstrologyDemoApp(QMainWindow):
    """天文图表演示应用程序"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.init_calculator()
    
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口标题和大小
        self.setWindowTitle("AstroChart 演示程序")
        self.resize(1200, 800)
        
        # 创建主布局
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建控制面板
        control_panel = self.create_control_panel()
        splitter.addWidget(control_panel)
        
        # 创建图表区域
        chart_container = QWidget()
        chart_layout = QVBoxLayout(chart_container)
        
        # 创建星盘图表组件
        self.chart = AstroChart(parent=chart_container)
        chart_layout.addWidget(self.chart)
        
        splitter.addWidget(chart_container)
        
        # 设置分割器初始大小比例
        splitter.setSizes([400, 800])
        
        # 添加分割器到主布局
        main_layout.addWidget(splitter)
        
        # 设置中心部件
        self.setCentralWidget(main_widget)
    
    def init_calculator(self):
        """初始化天文计算器"""
        # 创建计算器实例，使用默认值
        self.calculator = AstroCalculator()
    
    def create_control_panel(self):
        """创建控制面板"""
        panel = QWidget()
        main_layout = QVBoxLayout(panel)
        
        # 时间输入区域
        time_group = QGroupBox("时间设置")
        time_layout = QGridLayout(time_group)
        
        # 第一个日期时间（本命盘）
        time_layout.addWidget(QLabel("第一个日期时间:"), 0, 0)
        self.date_time1_edit = QLineEdit("2000-01-01 12:00")
        time_layout.addWidget(self.date_time1_edit, 0, 1)
        
        # 第二个日期时间（行运盘）
        time_layout.addWidget(QLabel("第二个日期时间:"), 1, 0)
        self.date_time2_edit = QLineEdit("2024-01-01 12:00")
        time_layout.addWidget(self.date_time2_edit, 1, 1)
        
        # 显示模式选择
        time_layout.addWidget(QLabel("显示模式:"), 2, 0)
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["单星盘模式", "行运盘模式"])
        self.mode_combo.setCurrentIndex(1)  # 默认行运盘模式
        time_layout.addWidget(self.mode_combo, 2, 1)
        
        # 位置设置区域
        location_group = QGroupBox("位置设置")
        location_layout = QGridLayout(location_group)
        
        location_layout.addWidget(QLabel("纬度 (度):"), 0, 0)
        self.lat_spin = QDoubleSpinBox()
        self.lat_spin.setRange(-90, 90)
        self.lat_spin.setDecimals(4)
        self.lat_spin.setValue(34.6197)  # 洛阳纬度
        location_layout.addWidget(self.lat_spin, 0, 1)
        
        location_layout.addWidget(QLabel("经度 (度):"), 1, 0)
        self.lon_spin = QDoubleSpinBox()
        self.lon_spin.setRange(-180, 180)
        self.lon_spin.setDecimals(4)
        self.lon_spin.setValue(112.454)  # 洛阳经度
        location_layout.addWidget(self.lon_spin, 1, 1)
        
        # 宫位系统设置
        location_layout.addWidget(QLabel("宫位系统:"), 2, 0)
        self.house_system_combo = QComboBox()
        self.house_system_combo.addItems(["Placidus", "Koch", "Equal", "Whole", "Topocentric", "Campanus", "Regiomontanus"])
        self.house_system_combo.setCurrentIndex(0)
        location_layout.addWidget(self.house_system_combo, 2, 1)
        
        # 相位设置区域
        aspect_group = QGroupBox("相位设置")
        aspect_layout = QGridLayout(aspect_group)
        
        aspect_layout.addWidget(QLabel("显示相位:"), 0, 0)
        self.show_aspects_check = QCheckBox()
        self.show_aspects_check.setChecked(True)
        aspect_layout.addWidget(self.show_aspects_check, 0, 1)
        
        aspect_layout.addWidget(QLabel("相位容许度 (度):"), 1, 0)
        self.aspect_orb_spin = QDoubleSpinBox()
        self.aspect_orb_spin.setRange(0.1, 10.0)
        self.aspect_orb_spin.setDecimals(1)
        self.aspect_orb_spin.setValue(3.0)
        aspect_layout.addWidget(self.aspect_orb_spin, 1, 1)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        # 计算按钮
        self.calculate_button = QPushButton("计算并显示")
        self.calculate_button.clicked.connect(self.on_calculate)
        button_layout.addWidget(self.calculate_button)
        
        # 重置按钮
        self.reset_button = QPushButton("重置")
        self.reset_button.clicked.connect(self.on_reset)
        button_layout.addWidget(self.reset_button)
        
        # 添加所有组到主布局
        main_layout.addWidget(time_group)
        main_layout.addWidget(location_group)
        main_layout.addWidget(aspect_group)
        main_layout.addLayout(button_layout)
        main_layout.addStretch()
        
        return panel
    
    def on_calculate(self):
        """计算并显示星盘"""
        try:
            # 获取输入数据
            date_time1 = self.date_time1_edit.text().strip()
            date_time2 = self.date_time2_edit.text().strip()
            mode = self.mode_combo.currentText()
            lat = self.lat_spin.value()
            lon = self.lon_spin.value()
            house_system = self.house_system_combo.currentText()
            show_aspects = self.show_aspects_check.isChecked()
            aspect_orb = self.aspect_orb_spin.value()
            
            # 更新计算器设置
            self.calculator.update_location(lat, lon)
            self.calculator.update_house_system(house_system)
            
            # 更新相位设置
            self.chart.set_aspect_settings(show_aspects, aspect_orb)
            
            # 根据模式计算数据
            if mode == "单星盘模式":
                logger.info(f"计算单星盘: {date_time1}")
                chart_data = self.calculator.calculate_chart(date_time1)
                self.chart.set_data(chart_data, None)
            else:  # 行运盘模式
                logger.info(f"计算行运盘: 本命盘={date_time1}, 行运盘={date_time2}")
                radix_data, transit_data = self.calculator.calculate_transit_chart(date_time1, date_time2)
                self.chart.set_data(radix_data, transit_data)
            
        except Exception as e:
            logger.error(f"计算过程中出错: {e}")
            QMessageBox.critical(self, "计算错误", f"计算过程中出现错误:\n{str(e)}")
    
    def on_reset(self):
        """重置所有设置"""
        # 重置时间
        self.date_time1_edit.setText("2000-01-01 12:00")
        self.date_time2_edit.setText("2024-01-01 12:00")
        
        # 重置位置
        self.lat_spin.setValue(34.6197)
        self.lon_spin.setValue(112.454)
        
        # 重置宫位系统
        self.house_system_combo.setCurrentIndex(0)
        
        # 重置相位设置
        self.show_aspects_check.setChecked(True)
        self.aspect_orb_spin.setValue(5.0)
        
        # 重置模式
        self.mode_combo.setCurrentIndex(1)
        
        # 清除图表
        self.chart.set_data({}, {})

if __name__ == "__main__":
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 创建并显示主窗口
    window = AstrologyDemoApp()
    window.show()
    
    # 运行应用程序主循环
    sys.exit(app.exec_())