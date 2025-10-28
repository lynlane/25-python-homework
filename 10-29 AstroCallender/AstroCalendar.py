import sys
import json
import time
import os
from dataclasses import dataclass
from typing import Dict, Set, Tuple, Optional, List, Any

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QGridLayout, QDateEdit, QListWidget,
    QListWidgetItem, QMessageBox, QLineEdit, QInputDialog, QGroupBox, QComboBox,
    QDoubleSpinBox, QCheckBox, QMenu, QAction, QSplitter, QFrame
)
from PyQt5.QtCore import QDate, Qt, QThread, pyqtSignal, QUrl, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QColor, QPainter, QBrush, QPixmap
from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

# 导入占星相关模块
try:
    from AstroCalculate import AstroCalculator
    from AstroChart import AstroChart
except ImportError:
    print("警告: 无法导入占星模块，相关功能可能无法使用")


# ---------------------- 工具函数和常量 ----------------------
class Constants:
    """应用常量定义"""
    TODO_FILE = "todo_list.txt"
    MIN_REQUEST_INTERVAL = 2  # 网络请求最小间隔（秒）
    MAX_RETRY_COUNT = 2       # 最大重试次数
    BUTTON_SIZE = (90, 90)    # 日历按钮大小，增大以容纳农历信息


def is_leap_year(year: int) -> bool:
    """判断是否为闰年"""
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def format_date(year: int, month: int, day: int) -> str:
    """格式化日期为字符串"""
    return f"{year}-{month:02d}-{day:02d}"


# ---------------------- 农历信息工具 ----------------------
@dataclass
class LunarInfo:
    """农历信息数据类"""
    month: int
    day: int
    month_name: str
    day_name: str
    is_first_day: bool


def get_lunar_info(year: int, month: int, day: int) -> Optional[LunarInfo]:
    """获取指定日期的农历信息，添加异常捕获和简化处理"""
    try:
        # 尝试导入lunar-python库
        from lunar_python import Lunar, Solar
        solar = Solar.fromYmd(year, month, day)
        lunar = solar.getLunar()
        
        return LunarInfo(
            month=lunar.getMonth(),
            day=lunar.getDay(),
            month_name=lunar.getMonthInChinese(),
            day_name=lunar.getDayInChinese(),
            is_first_day=lunar.getDay() == 1
        )
    except ImportError:
        print("警告: 未安装lunar-python库，无法获取农历信息")
        return None
    except Exception as e:
        print(f"获取农历信息失败: {str(e)}")
        # 失败时返回默认值，避免程序崩溃
        return LunarInfo(
            month=0,
            day=0,
            month_name="",
            day_name="",
            is_first_day=False
        )


# ---------------------- 节假日管理 ----------------------
class HolidayManager:
    """节假日管理类，负责获取和缓存节假日信息"""
    
    def __init__(self):
        self.manager = QNetworkAccessManager()
        self.manager.finished.connect(self._on_reply_finished)
        self.holidays_cache: Dict[Tuple[int, int, int], str] = {}  # {(year, month, day): "节日名称"}
        self.requesting_years: Set[int] = set()  # 正在请求的年份
        self.retry_queue: Dict[int, int] = {}  # 重试队列 {year: retry_count}
        self.last_request_time = 0  # 上次请求时间
        self.current_year = QDate.currentDate().year()
        self.mutex = QMutex()
        self.callback = None  # 数据更新后的回调函数
    
    def set_callback(self, callback):
        """设置数据更新后的回调函数"""
        self.callback = callback
    
    def is_future_year(self, year: int) -> bool:
        """判断是否为未来年份"""
        return year > self.current_year
    
    def get_holiday(self, year: int, month: int, day: int) -> Optional[str]:
        """获取指定日期的节假日"""
        # 对于未来年份，使用预设规则
        if self.is_future_year(year):
            return self._get_future_holiday(year, month, day)
        
        # 检查缓存
        key = (year, month, day)
        with QMutexLocker(self.mutex):
            if key in self.holidays_cache:
                return self.holidays_cache[key]
        
        # 如果该年份的数据尚未请求，则触发请求
        self._fetch_holidays(year)
        return None
    
    def _get_future_holiday(self, year: int, month: int, day: int) -> Optional[str]:
        """对于未来年份，根据预设规则生成节假日信息"""
        # 元旦：1月1日
        if month == 1 and day == 1:
            return "元旦"
        # 劳动节：5月1日
        if month == 5 and day == 1:
            return "劳动节"
        # 国庆节：10月1日
        if month == 10 and day == 1:
            return "国庆节"
        return None
    
    def _fetch_holidays(self, year: int):
        """获取指定年份的节假日数据"""
        # 未来年份不发起API请求
        if self.is_future_year(year):
            return
        
        # 检查缓存中是否已有该年份数据
        with QMutexLocker(self.mutex):
            has_year_data = any(key[0] == year for key in self.holidays_cache.keys())
            if has_year_data:
                return
        
        # 检查是否正在请求或等待重试
        with QMutexLocker(self.mutex):
            if year in self.requesting_years or year in self.retry_queue:
                return
        
        # 检查请求频率
        current_time = time.time()
        if current_time - self.last_request_time < Constants.MIN_REQUEST_INTERVAL:
            with QMutexLocker(self.mutex):
                self.retry_queue[year] = 0
            QTimer.singleShot(1000, self._process_retry_queue)
            return
        
        # 发起请求
        with QMutexLocker(self.mutex):
            self.requesting_years.add(year)
        self.last_request_time = current_time
        
        url = f"https://timor.tech/api/holiday/year/{year}/?type=Y"
        request = QNetworkRequest(QUrl(url))
        self.manager.get(request)
    
    def _process_retry_queue(self):
        """处理重试队列"""
        with QMutexLocker(self.mutex):
            if not self.retry_queue:
                return
            year, retry_count = self.retry_queue.popitem()
        
        if self.is_future_year(year):
            return
        
        if retry_count < Constants.MAX_RETRY_COUNT:
            current_time = time.time()
            if current_time - self.last_request_time >= Constants.MIN_REQUEST_INTERVAL:
                self._fetch_holidays(year)
            else:
                with QMutexLocker(self.mutex):
                    self.retry_queue[year] = retry_count + 1
                QTimer.singleShot(1000, self._process_retry_queue)
    
    def _on_reply_finished(self, reply: QNetworkReply):
        """处理API返回结果"""
        # 从URL中提取年份
        year = None
        url_str = reply.url().toString()
        try:
            year_str = url_str.split("/year/")[1].split("/")[0]
            year = int(year_str)
        except (IndexError, ValueError):
            reply.deleteLater()
            return
        
        # 移除请求中标记
        with QMutexLocker(self.mutex):
            if year in self.requesting_years:
                self.requesting_years.remove(year)
        
        try:
            if reply.error() == QNetworkReply.NoError:
                data = reply.readAll().data()
                result = json.loads(data)
                
                if result.get("code") == 0:
                    holidays = result.get("holiday", {})
                    count = 0
                    
                    for date_key, info in holidays.items():
                        try:
                            # 尝试从info中获取完整日期
                            full_date = info.get("date") or date_key
                            
                            # 确保日期格式正确
                            parts = full_date.split("-")
                            if len(parts) == 2:  # MM-DD格式
                                y, m, d = year, int(parts[0]), int(parts[1])
                            elif len(parts) == 3:  # YYYY-MM-DD格式
                                y, m, d = map(int, parts)
                            else:
                                continue
                            
                            # 存储到缓存
                            with QMutexLocker(self.mutex):
                                self.holidays_cache[(y, m, d)] = info.get("name", "")
                            count += 1
                        except (ValueError, TypeError):
                            continue
                    
                    # 触发回调
                    if self.callback:
                        QTimer.singleShot(0, self.callback)
            else:
                # 处理 Too Many Requests 错误
                if "Too Many Requests" in reply.errorString() and year:
                    with QMutexLocker(self.mutex):
                        self.retry_queue[year] = 0
                    QTimer.singleShot(3000, self._process_retry_queue)
        except Exception as e:
            print(f"处理节假日数据失败: {str(e)}")
        finally:
            reply.deleteLater()


# ---------------------- 待办事项管理 ----------------------
@dataclass
class TodoItem:
    """待办事项数据类"""
    date: str
    content: str
    status: str  # "0" 未完成, "1" 已完成


class TodoManager:
    """待办事项管理类"""
    
    @staticmethod
    def load_todos() -> List[TodoItem]:
        """加载本地待办事项"""
        if not os.path.exists(Constants.TODO_FILE):
            return []
        
        try:
            items = []
            with open(Constants.TODO_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        parts = line.strip().split("|")
                        if len(parts) >= 3:
                            items.append(TodoItem(
                                date=parts[0],
                                content=parts[1],
                                status=parts[2]
                            ))
            return items
        except Exception as e:
            print(f"加载待办事项失败: {str(e)}")
            return []
    
    @staticmethod
    def save_todos(todo_list: List[TodoItem]):
        """保存待办事项到本地文件"""
        try:
            with open(Constants.TODO_FILE, "w", encoding="utf-8") as f:
                for item in todo_list:
                    f.write(f"{item.date}|{item.content}|{item.status}\n")
        except Exception as e:
            print(f"保存待办事项失败: {str(e)}")
    
    @staticmethod
    def get_pending_dates() -> Set[str]:
        """获取所有有未完成待办事项的日期"""
        todo_items = TodoManager.load_todos()
        return {item.date for item in todo_items if item.status == "0"}


# ---------------------- 天气功能 ----------------------
class WeatherInfo:
    """天气信息类"""
    
    @staticmethod
    def get_weather(city: str) -> str:
        """爬取中国天气网指定城市的实时天气"""
        city_map = {
            "北京": "101010100", "上海": "101020100", "广州": "101280101",
            "深圳": "101280601", "杭州": "101210101", "成都": "101270101"
        }

        if city not in city_map:
            return f"暂不支持查询{city}的天气，目前支持：{', '.join(city_map.keys())}"

        try:
            from bs4 import BeautifulSoup
            import requests

            url = f"http://www.weather.com.cn/weather/{city_map[city]}.shtml"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }

            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = "utf-8"
            soup = BeautifulSoup(response.text, "html.parser")

            temp = soup.find("p", class_="tem").text.strip() if soup.find("p", class_="tem") else "未知"
            weather = soup.find("p", class_="wea").text.strip() if soup.find("p", class_="wea") else "未知"
            wind = soup.find("p", class_="win").text.strip() if soup.find("p", class_="win") else "未知"

            return f"{city}实时天气：\n温度：{temp}\n状况：{weather}\n风向风力：{wind}"
        except ImportError:
            return "未安装必要库(bs4或requests)，无法获取天气"
        except Exception as e:
            return f"天气查询失败：{str(e)}"


class WeatherFetcher(QThread):
    """天气获取线程"""
    finished = pyqtSignal(str)

    def __init__(self, city: str):
        super().__init__()
        self.city = city
        self.is_running = True

    def run(self):
        try:
            if self.is_running:
                weather_info = WeatherInfo.get_weather(self.city)
                self.finished.emit(weather_info)
        except Exception as e:
            self.finished.emit(f"天气获取线程错误: {str(e)}")

    def stop(self):
        """停止线程"""
        self.is_running = False


# ---------------------- GUI组件 ----------------------
class CalendarDayButton(QPushButton):
    """自定义日历日期按钮"""
    
    def __init__(self, text: str, date: Tuple[int, int, int], 
                 is_current_month: bool = True, is_holiday: bool = False, 
                 parent=None, calendar_window=None):
        super().__init__(text, parent)
        self.date = date  # (year, month, day)
        self.is_current_month = is_current_month
        self.is_holiday = is_holiday
        # 计算是否为周末（周日或周六）
        date_obj = QDate(date[0], date[1], date[2])
        weekday = date_obj.dayOfWeek()
        self.is_weekend = weekday == 7 or weekday == 6  # 7是周日，6是周六
        self.is_selected = False
        self.is_today = False
        self.has_todo = False  # 是否有待办事项
        self.calendar_window = calendar_window  # 引用主窗口
        self.chart_type = 0  # 0: 无, 1: 星图1, 2: 星图2
        self._last_style = ""  # 缓存上次的样式字符串

        # 设置样式
        self.setMinimumSize(*Constants.BUTTON_SIZE)
        self.setMaximumSize(*Constants.BUTTON_SIZE)
        
        # 设置右键菜单
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        
        # 初始更新样式
        self.update_style()
    
    def _show_context_menu(self, position):
        """显示右键菜单"""
        if not self.calendar_window:
            return
            
        menu = QMenu(self)
        
        # 添加菜单选项
        action_chart1 = QAction("作为星图1", self)
        action_chart1.triggered.connect(lambda: self.set_chart_type(1))
        
        action_chart2 = QAction("作为星图2", self)
        action_chart2.triggered.connect(lambda: self.set_chart_type(2))
        
        menu.addAction(action_chart1)
        menu.addAction(action_chart2)
        
        # 显示菜单
        menu.exec_(self.mapToGlobal(position))
    
    def set_chart_type(self, chart_type: int):
        """设置当前日期为星图1或星图2"""
        try:
            if not self.calendar_window:
                return
            
            # 验证chart_type
            if chart_type not in [1, 2]:
                return
            
            # 设置新标记
            self.chart_type = chart_type
            
            # 调用主窗口的方法来更新参数
            if hasattr(self.calendar_window, 'set_chart_date'):
                chart_type_str = 'chart1' if chart_type == 1 else 'chart2'
                self.calendar_window.set_chart_date(chart_type_str, self.date)
            elif hasattr(self.calendar_window, 'update_chart_marks'):
                # 兼容旧逻辑
                if hasattr(self.calendar_window, 'chart1_date'):
                    if chart_type == 1:
                        self.calendar_window.chart1_date = self.date
                    elif self.calendar_window.chart1_date == self.date:
                        self.calendar_window.chart1_date = None
                
                if hasattr(self.calendar_window, 'chart2_date'):
                    if chart_type == 2:
                        self.calendar_window.chart2_date = self.date
                    elif self.calendar_window.chart2_date == self.date:
                        self.calendar_window.chart2_date = None
                
                # 更新标记
                self.calendar_window.update_chart_marks()
                
                # 更新参数面板和重新计算星盘
                if hasattr(self.calendar_window, 'update_chart_parameters'):
                    self.calendar_window.update_chart_parameters()
                
                if hasattr(self.calendar_window, 'on_calculate_chart'):
                    try:
                        self.calendar_window.on_calculate_chart()
                    except Exception:
                        pass
            
            # 更新按钮样式
            self.update_style()
        except Exception:
            # 静默错误处理
            self.chart_type = 0
    
    def update_style(self):
        """更新按钮样式"""
        try:
            # 构建样式字符串
            style = ["QPushButton {"]
            
            # 基础样式设置
            style.append("    font-size: 14px;")
            style.append("    text-align: center;")
            style.append("    padding: 5px;")
            style.append("    border: 1px solid #ccc;")
            style.append("    background-color: white;")
            
            # 非当月日期置灰
            if not self.is_current_month:
                style.append("    color: #808080;")
                style.append("    background-color: #f5f5f5;")
            else:
                # 节假日或周末标红
                if self.is_holiday or self.is_weekend:
                    style.append("    color: #ff0000;")
                    style.append("    font-weight: bold;")
            
            # 今日日期特殊样式
            if self.is_today:
                style.append("    background-color: #e6f4ea;")
                style.append("    border: 2px solid #28a745;")
                style.append("    font-weight: bold;")
            
            # 选中日期样式
            if self.is_selected:
                style.append("    background-color: #d1ecf1;")
                style.append("    border: 2px solid #17a2b8;")
                style.append("    font-weight: bold;")
            
            style.append("}")
            style.append("QPushButton:hover {")
            style.append("    background-color: #f8f9fa;")
            style.append("}")
            style.append("QPushButton:pressed {")
            style.append("    background-color: #e9ecef;")
            style.append("}")
            
            # 构建完整样式
            new_style = "\n".join(style)
            
            # 只有当样式真正改变时才应用
            if new_style != self._last_style:
                self.setStyleSheet(new_style)
                self._last_style = new_style
                self.update()  # 触发重绘
        except Exception:
            # 静默错误处理
            pass
    
    def paintEvent(self, event):
        """重写绘制事件，在右上角绘制红点表示待办事项，并绘制星图标记"""
        try:
            # 先调用父类方法完成基本绘制
            super().paintEvent(event)

            # 如果有待办事项，绘制红点
            if self.has_todo:
                painter = QPainter(self)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(QBrush(QColor(255, 0, 0)))
                painter.setPen(Qt.NoPen)
                # 在右上角绘制一个小圆圈
                painter.drawEllipse(self.width() - 12, 5, 8, 8)
            
            # 绘制星图标记
            if self.chart_type == 1:
                # 星盘1（本命盘）使用红色，与AstroChart.py保持一致
                painter = QPainter(self)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(QBrush(Qt.red))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(10, self.height() - 15, 8, 8)
            elif self.chart_type == 2:
                # 星盘2（行运盘）使用蓝色，与AstroChart.py保持一致
                painter = QPainter(self)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setBrush(QBrush(Qt.blue))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(self.width() - 25, self.height() - 15, 8, 8)
        except Exception:
            # 静默错误处理
            pass


# ---------------------- 主应用类 ----------------------
class DateTool(QWidget):
    """日历工具主类"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.today = QDate.currentDate()
        self.current_display_date = QDate(self.today.year(), self.today.month(), 1)
        self.selected_date = (self.today.year(), self.today.month(), self.today.day())
        self.todo_dates = set()
        
        # 星盘相关属性
        self.chart1_date = None
        self.chart2_date = None
        self.calendar_buttons: Dict[Tuple[int, int, int], CalendarDayButton] = {}
        self._last_selected_button = None
        
        # 初始化管理器
        self.holiday_manager = HolidayManager()
        self.holiday_manager.set_callback(self.update_calendar)
        
        # 初始化计算器和图表
        try:
            self.calculator = AstroCalculator()
            self.chart_widget = AstroChart()
        except Exception:
            self.calculator = None
            self.chart_widget = None
        
        # 组件状态管理 - 使用字典存储每个组件的状态信息
        # 添加size属性以保存组件大小
        self.components = {
            'calendar': {'visible': True, 'widget': None, 'initialized': False, 'size': 700},
            'todo': {'visible': False, 'widget': None, 'initialized': False, 'size': 300},
            'astronomy': {'visible': True, 'widget': None, 'initialized': False, 'size': 330}  # 增加天文组件宽度以确保星盘完整显示
        }
        
        # 保存上次可见的组件列表
        self.last_visible_components = None
        
        # 初始化UI
        self.init_ui()
        self.update_calendar()
    
    def init_ui(self):
        """初始化界面 - 使用更专业的布局管理架构"""
        # 创建主布局
        main_layout = QVBoxLayout(self)
        
        # 创建水平分割器作为主要布局容器
        self.horizontal_splitter = QSplitter(Qt.Horizontal)
        self.horizontal_splitter.setChildrenCollapsible(False)  # 防止子部件被压缩到不可见
        self.horizontal_splitter.setHandleWidth(5)  # 设置分隔线宽度
        
        # 初始化所有面板容器
        self._init_panel_containers()
        
        # 添加分割器到主布局
        main_layout.addWidget(self.horizontal_splitter, 1)
        
        self.setLayout(main_layout)
        
        # 初始布局设置
        self.update_layout(True, True, False)
    
    def _init_panel_containers(self):
        """初始化所有面板容器"""
        # 创建面板容器并设置布局属性
        self.todo_panel = QWidget()
        self.todo_layout = QVBoxLayout(self.todo_panel)
        self.todo_layout.setContentsMargins(5, 5, 5, 5)
        
        self.calendar_panel = QWidget()
        self.calendar_layout = QVBoxLayout(self.calendar_panel)
        self.calendar_layout.setContentsMargins(5, 5, 5, 5)
        
        # 确保astronomy_panel始终被初始化
        self.astronomy_panel = QWidget()
        self.astronomy_layout = QVBoxLayout(self.astronomy_panel)
        self.astronomy_layout.setContentsMargins(5, 5, 5, 5)
    
    def _init_calendar_tab(self):
        """初始化日历面板"""
        # 年月导航栏 - 参考Calendar.py完善
        self.nav_layout = QHBoxLayout()
        
        # 上年按钮
        self.prev_year_btn = QPushButton("<< 上年")
        self.prev_year_btn.clicked.connect(self._show_prev_year)
        self.nav_layout.addWidget(self.prev_year_btn)
        
        # 上月按钮
        self.prev_month_btn = QPushButton("上月")
        self.prev_month_btn.clicked.connect(self._show_prev_month)
        self.nav_layout.addWidget(self.prev_month_btn)
        
        self.current_date_label = QLabel("2024年 1月")
        self.current_date_label.setAlignment(Qt.AlignCenter)
        font = QFont()
        font.setBold(True)
        font.setPointSize(12)
        self.current_date_label.setFont(font)
        self.nav_layout.addWidget(self.current_date_label, 1)
        
        # 下月按钮
        self.next_month_btn = QPushButton("下月")
        self.next_month_btn.clicked.connect(self._show_next_month)
        self.nav_layout.addWidget(self.next_month_btn)
        
        # 下年按钮
        self.next_year_btn = QPushButton("下年 >>")
        self.next_year_btn.clicked.connect(self._show_next_year)
        self.nav_layout.addWidget(self.next_year_btn)
        
        # 添加城市选择和今日日期显示
        self.weather_layout = QHBoxLayout()
        self.weather_layout.addWidget(QLabel("城市:"))
        self.city_combo = QComboBox()
        self.city_combo.addItems(["北京", "上海", "广州", "深圳", "郑州"])
        self.weather_layout.addWidget(self.city_combo)
        
        # 添加今日日期显示
        self.today_date_label = QLabel("今天: ")
        self.update_today_label()
        self.weather_layout.addWidget(self.today_date_label)
        self.weather_layout.addStretch()
        
        # 星期标题
        self.week_layout = QHBoxLayout()
        week_days = ["日", "一", "二", "三", "四", "五", "六"]
        for day in week_days:
            label = QLabel(day)
            label.setAlignment(Qt.AlignCenter)
            self.week_layout.addWidget(label, 1)
        
        # 日历网格
        self.calendar_grid = QGridLayout()
        self.calendar_grid.setSpacing(5)
        
        # 日期信息显示
        self.date_info_label = QLabel("日期信息")
        self.date_info_label.setFrameStyle(QFrame.Panel | QFrame.Sunken)
        self.date_info_label.setMinimumHeight(100)
        
        # 添加到日历布局
        self.calendar_layout.addLayout(self.nav_layout)
        self.calendar_layout.addLayout(self.weather_layout)
        self.calendar_layout.addLayout(self.week_layout)
        self.calendar_layout.addLayout(self.calendar_grid, 1)
        self.calendar_layout.addWidget(self.date_info_label)
    
    def _init_todo_tab(self):
        """初始化待办事项面板"""
        # 日期选择器
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("选择日期:"))
        self.todo_date_edit = QDateEdit()
        self.todo_date_edit.setDate(QDate.currentDate())
        self.todo_date_edit.setCalendarPopup(True)
        date_layout.addWidget(self.todo_date_edit)
        self.todo_layout.addLayout(date_layout)
        
        # 待办内容输入框
        content_layout = QHBoxLayout()
        content_layout.addWidget(QLabel("待办内容:"))
        self.todo_content_edit = QLineEdit()
        self.todo_content_edit.setPlaceholderText("请输入待办事项内容...")
        content_layout.addWidget(self.todo_content_edit, 1)
        self.todo_layout.addLayout(content_layout)
        
        # 待办事项列表
        self.todo_list_widget = QListWidget()
        self._refresh_todo_list()
        self.todo_layout.addWidget(self.todo_list_widget, 1)
        
        # 添加/完成按钮
        button_layout = QHBoxLayout()
        self.add_todo_btn = QPushButton("添加待办")
        self.add_todo_btn.clicked.connect(self._add_todo_item)
        
        self.complete_todo_btn = QPushButton("标记完成")
        self.complete_todo_btn.clicked.connect(self._complete_todo_item)
        
        self.clear_todo_btn = QPushButton("清空列表")
        self.clear_todo_btn.clicked.connect(self._clear_todo_list)
        
        button_layout.addWidget(self.add_todo_btn)
        button_layout.addWidget(self.complete_todo_btn)
        button_layout.addWidget(self.clear_todo_btn)
        
        self.todo_layout.addLayout(button_layout)
    
    def _init_chart_tab(self):
        """初始化天文面板"""
        # 创建分隔器
        splitter = QSplitter(Qt.Vertical)
        
        # 图表区域 - 添加最小大小限制确保星盘完整显示
        chart_container = QWidget()
        chart_container.setMinimumSize(200, 200)  # 设置图表容器的最小大小
        chart_layout = QVBoxLayout(chart_container)
        chart_layout.setContentsMargins(5, 5, 5, 5)
        
        # 确保chart_widget有足够的最小大小
        if self.chart_widget:
            self.chart_widget.setMinimumSize(100, 100)  # 设置星盘的最小尺寸
        
        chart_layout.addWidget(self.chart_widget)
        
        # 参数面板
        self.chart_params_panel = self._create_chart_params_panel()
        self.chart_params_panel.setMinimumHeight(400)  # 设置参数面板的最小高度
        
        # # 信息显示区域
        # self.info_display = QTextEdit()
        # self.info_display.setReadOnly(True)
        # self.info_display.setMinimumHeight(150)  # 设置信息显示区域的最小高度
        
        splitter.addWidget(chart_container)
        splitter.addWidget(self.chart_params_panel)
        # splitter.addWidget(self.info_display)
        
        # 设置分隔器比例
        splitter.setSizes([200, 200, 150])
        
        # 设置垂直分割器的最小大小
        splitter.setMinimumSize(200, 200)
        
        self.astronomy_layout.addWidget(splitter)
    
    def _create_chart_params_panel(self):
        """创建星盘参数面板 - 重构为分组布局"""
        panel_widget = QWidget()
        main_layout = QVBoxLayout(panel_widget)
        
        # 模式选择组
        mode_group = QGroupBox("星盘模式")
        mode_layout = QHBoxLayout()
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["单星盘模式", "行运盘模式"])
        self.mode_combo.setCurrentIndex(0)  # 默认单星盘模式
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        mode_layout.addWidget(QLabel("模式:"))
        mode_layout.addWidget(self.mode_combo, 1)
        mode_group.setLayout(mode_layout)
        
        # 日期时间设置组
        time_group = QGroupBox("星盘时间")
        time_layout = QGridLayout()
        
        # 星图1日期时间
        time_layout.addWidget(QLabel("星图1时间:"), 0, 0)
        self.date_time1_edit = QLineEdit("2000-01-01 12:00")
        self.date_time1_edit.setStyleSheet("padding: 4px;")
        self.date_time1_edit.textChanged.connect(self._on_date_time1_changed)
        time_layout.addWidget(self.date_time1_edit, 0, 1)
        
        # 星图2日期时间
        self.star_chart2_label = QLabel("星图2时间:")
        time_layout.addWidget(self.star_chart2_label, 1, 0)
        self.date_time2_edit = QLineEdit("2024-01-01 12:00")
        self.date_time2_edit.setStyleSheet("padding: 4px;")
        self.date_time2_edit.textChanged.connect(self._on_date_time2_changed)
        time_layout.addWidget(self.date_time2_edit, 1, 1)
        time_group.setLayout(time_layout)
        
        # 位置设置组
        location_group = QGroupBox("地理位置")
        location_layout = QGridLayout()
        
        location_layout.addWidget(QLabel("纬度:"), 0, 0)
        
        # 初始化后立即根据模式设置星盘2的显示状态
        self._on_mode_changed()
        self.lat_spin = QDoubleSpinBox()
        self.lat_spin.setRange(-90.0, 90.0)
        self.lat_spin.setDecimals(4)
        self.lat_spin.setValue(34.6197)
        self.lat_spin.valueChanged.connect(self._on_params_changed)
        location_layout.addWidget(self.lat_spin, 0, 1)
        
        location_layout.addWidget(QLabel("经度:"), 1, 0)
        self.lon_spin = QDoubleSpinBox()
        self.lon_spin.setRange(-180.0, 180.0)
        self.lon_spin.setDecimals(4)
        self.lon_spin.setValue(112.4540)
        self.lon_spin.valueChanged.connect(self._on_params_changed)
        location_layout.addWidget(self.lon_spin, 1, 1)
        location_group.setLayout(location_layout)
        
        # 显示设置组
        display_group = QGroupBox("显示设置")
        display_layout = QVBoxLayout()
        
        # 宫位系统
        house_layout = QHBoxLayout()
        house_layout.addWidget(QLabel("宫位系统:"))
        self.house_system_combo = QComboBox()
        self.house_system_combo.addItems(["Placidus", "Koch", "Porphyry", "Regiomontanus", "Campanus"])
        self.house_system_combo.setCurrentIndex(0)
        self.house_system_combo.currentIndexChanged.connect(self._on_params_changed)
        house_layout.addWidget(self.house_system_combo, 1)
        
        # 相位设置
        aspect_layout = QHBoxLayout()
        self.show_aspects_check = QCheckBox("显示相位")
        self.show_aspects_check.setChecked(True)
        self.show_aspects_check.stateChanged.connect(self._on_params_changed)
        aspect_layout.addWidget(self.show_aspects_check)
        
        aspect_layout.addWidget(QLabel("相位容许度:"))
        self.aspect_orb_spin = QDoubleSpinBox()
        self.aspect_orb_spin.setRange(0.1, 10.0)
        self.aspect_orb_spin.setDecimals(1)
        self.aspect_orb_spin.setValue(3.0)
        self.aspect_orb_spin.valueChanged.connect(self._on_params_changed)
        aspect_layout.addWidget(self.aspect_orb_spin)
        aspect_layout.addStretch()
        
        display_layout.addLayout(house_layout)
        display_layout.addLayout(aspect_layout)
        display_group.setLayout(display_layout)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        self.calculate_btn = QPushButton("计算星盘")
        self.calculate_btn.setMinimumHeight(30)
        self.calculate_btn.clicked.connect(self.on_calculate_chart)
        button_layout.addWidget(self.calculate_btn)
        
        self.reset_btn = QPushButton("重置参数")
        self.reset_btn.setMinimumHeight(30)
        self.reset_btn.clicked.connect(self.on_reset_chart)
        button_layout.addWidget(self.reset_btn)
        
        # 添加所有组到主布局
        main_layout.addWidget(mode_group)
        main_layout.addWidget(time_group)
        main_layout.addWidget(location_group)
        main_layout.addWidget(display_group)
        main_layout.addLayout(button_layout)
        
        # 添加样式
        panel_widget.setStyleSheet("""
            QGroupBox {
                border: 1px solid #ccc;
                border-radius: 6px;
                margin-top: 10px;
                padding: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 5px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
            }
        """)
        
        return panel_widget
    
    def _show_prev_month(self):
        """显示上个月"""
        self.current_display_date = self.current_display_date.addMonths(-1)
        self.update_calendar()
    
    def _show_next_month(self):
        """显示下个月"""
        self.current_display_date = self.current_display_date.addMonths(1)
        self.update_calendar()
    
    def _show_prev_year(self):
        """显示上一年"""
        self.current_display_date = self.current_display_date.addYears(-1)
        self.update_calendar()
    
    def _show_next_year(self):
        """显示下一年"""
        self.current_display_date = self.current_display_date.addYears(1)
        self.update_calendar()
    
    def _create_component(self, component_type):
        """使用工厂模式创建组件 - 懒加载方式"""
        # 只在需要时初始化组件，避免不必要的资源消耗
        if component_type == 'calendar' and not self.components['calendar']['initialized']:
            self._init_calendar_tab()
            self.components['calendar']['initialized'] = True
            self.components['calendar']['widget'] = self.calendar_panel
        
        elif component_type == 'todo' and not self.components['todo']['initialized']:
            self._init_todo_tab()
            self.components['todo']['initialized'] = True
            self.components['todo']['widget'] = self.todo_panel
        
        elif component_type == 'astronomy' and self.chart_widget and not self.components['astronomy']['initialized']:
            self._init_chart_tab()
            self.components['astronomy']['initialized'] = True
            self.components['astronomy']['widget'] = self.astronomy_panel
    
    def update_layout(self, calendar_visible, astronomy_visible, todo_visible):
        """根据菜单勾选状态更新布局 - 观察者模式实现"""
        # 更新组件状态
        self.components['calendar']['visible'] = calendar_visible
        self.components['todo']['visible'] = todo_visible
        self.components['astronomy']['visible'] = astronomy_visible and bool(self.chart_widget)
        
        # 固定组件大小，不再保存当前大小
        
        # 确保所有组件都已创建（懒加载）
        self._create_component('todo')
        self._create_component('calendar')
        if self.chart_widget:
            self._create_component('astronomy')
        
        # 控制组件可见性
        self.todo_panel.setVisible(todo_visible)
        self.calendar_panel.setVisible(calendar_visible)
        
        # 天文面板只有在有图表且可见时才显示
        if self.chart_widget:
            self.astronomy_panel.setVisible(astronomy_visible)
        
        # 确保至少有一个组件可见（防止空白界面）
        if not any([calendar_visible, astronomy_visible and bool(self.chart_widget), todo_visible]):
            # 默认显示日历
            self.components['calendar']['visible'] = True
            self.calendar_panel.setVisible(True)
            calendar_visible = True
        
        # 清空分割器中的所有组件
        for i in reversed(range(self.horizontal_splitter.count())):
            widget = self.horizontal_splitter.widget(i)
            if widget:
                widget.setParent(None)
        
        # 将可见组件添加到分割器中
        visible_widgets = []
        visible_component_types = []
        
        # 按照固定顺序添加组件
        if todo_visible:
            visible_widgets.append(self.todo_panel)
            visible_component_types.append('todo')
        
        if calendar_visible:
            visible_widgets.append(self.calendar_panel)
            visible_component_types.append('calendar')
        
        if astronomy_visible and self.chart_widget:
            visible_widgets.append(self.astronomy_panel)
            visible_component_types.append('astronomy')
        
        # 将可见组件添加到水平分割器
        for widget in visible_widgets:
            self.horizontal_splitter.addWidget(widget)
        
        # 设置固定的组件大小
        widget_sizes = [self.components[ctype]['size'] for ctype in visible_component_types]
        if widget_sizes:
            self.horizontal_splitter.setSizes(widget_sizes)
            # 设置每个组件的固定大小
            for i, widget in enumerate(visible_widgets):
                widget.setFixedWidth(self.components[visible_component_types[i]]['size'])
        
        # 保存当前可见组件列表
        self.last_visible_components = visible_component_types
        
        # 立即设置组件的固定大小
        for ctype in visible_component_types:
            if ctype == 'todo':
                self.todo_panel.setFixedWidth(self.components['todo']['size'])
            elif ctype == 'calendar':
                self.calendar_panel.setFixedWidth(self.components['calendar']['size'])
            elif ctype == 'astronomy' and self.chart_widget:
                # 为天文面板设置固定宽度和最小高度，确保星盘完整显示
                self.astronomy_panel.setFixedWidth(self.components['astronomy']['size'])
                self.astronomy_panel.setMinimumHeight(500)  # 设置最小高度确保星盘显示空间
        
        # 调整布局和强制重绘
        self.horizontal_splitter.updateGeometry()
        self.horizontal_splitter.repaint()
        
        # 延迟调整窗口大小，确保所有组件都已更新
        QTimer.singleShot(0, self._adjust_window_size)
    
    def _adjust_window_size(self):
        """根据固定组件大小计算并设置父窗口的最小必要大小"""
        # 尝试调整父窗口大小
        parent = self.parentWidget()
        if parent:
            # 计算所有可见组件的总宽度（使用固定的大小）
            total_width = 0
            visible_count = 0
            for component_type, component in self.components.items():
                if component['visible'] and (component_type != 'astronomy' or self.chart_widget):
                    total_width += component['size']
                    visible_count += 1
            
            # 加上边距和分隔线宽度
            separator_width = self.horizontal_splitter.handleWidth() * max(0, visible_count - 1)
            padding = 40  # 窗口边框和布局边距
            required_width = total_width + separator_width + padding
            
            # 必要的高度
            required_height = 900
            
            # 精确设置父窗口大小，确保刚好容纳所有可见组件
            parent.resize(required_width, required_height)
            parent.updateGeometry()
            
            # 设置父窗口的最小和最大大小为相同值，确保大小固定
            parent.setMinimumSize(required_width, required_height)
            parent.setMaximumSize(required_width, required_height)
    
    def update_today_label(self):
        """更新今日日期标签"""
        today = QDate.currentDate()
        year, month, day = today.year(), today.month(), today.day()
        weekday = ["日", "一", "二", "三", "四", "五", "六"][today.dayOfWeek() - 1]
        
        # 获取农历信息
        try:
            lunar_info = get_lunar_info(year, month, day)
            lunar_date_str = f"{lunar_info.month_name}{lunar_info.day_name}"
        except Exception:
            lunar_date_str = ""  # 出错时不显示农历
        
        # 检查是否为节假日
        holiday = self.holiday_manager.get_holiday(year, month, day)
        
        # 构建标签文本
        label_text = f"今天: {year}年{month}月{day}日 星期{weekday}"
        if lunar_date_str:
            label_text += f" {lunar_date_str}"
        if holiday:
            label_text += f" [假日: {holiday}]"
        
        self.today_date_label.setText(label_text)
    
    def _refresh_weather(self):
        """刷新天气信息"""
        try:
            city = self.city_combo.currentText()
            # 这里应该调用天气API获取数据
            # 为了演示，我们暂时显示占位符文本
            self.date_info_label.setText(f"正在获取 {city} 的天气信息...")
            
            # 模拟天气数据
            weather_text = f"{city} 天气信息:\n温度: 15-22°C\n天气: 多云转晴\n风力: 3-4级"
            
            # 更新UI
            self.date_info_label.setText(weather_text)
        except Exception as e:
            self.date_info_label.setText(f"获取天气信息失败: {str(e)}")
        self.update_calendar()
    
    def update_calendar(self):
        """更新日历显示"""
        try:
            # 刷新待办事项日期集合
            self.todo_dates = TodoManager.get_pending_dates()
            
            # 清空现有按钮但保存到缓存
            old_buttons = {}
            while self.calendar_grid.count():
                item = self.calendar_grid.takeAt(0)
                widget = item.widget()
                if widget and isinstance(widget, CalendarDayButton):
                    old_buttons[widget.date] = widget
                elif widget:
                    widget.deleteLater()
            
            # 更新标题
            year = self.current_display_date.year()
            month = self.current_display_date.month()
            # 检查是否为闰年，如果是则添加"闰"字
            leap_year_text = "闰" if QDate.isLeapYear(year) else ""
            self.current_date_label.setText(f"{year}{leap_year_text}年 {month}月")
            
            # 获取当月第一天是星期几
            first_day = self.current_display_date.dayOfWeek()
            first_day = 0 if first_day == 7 else first_day
            
            # 获取当月天数
            days_in_month = self.current_display_date.daysInMonth()
            
            # 获取上个月和下个月的年份和月份
            prev_month = month - 1 if month > 1 else 12
            prev_year = year if month > 1 else year - 1
            next_month = month + 1 if month < 12 else 1
            next_year = year if month < 12 else year + 1
            
            # 获取上个月的天数
            days_in_prev_month = QDate(prev_year, prev_month, 1).daysInMonth()
            
            # 今天的日期元组
            today_tuple = (self.today.year(), self.today.month(), self.today.day())
            
            # 添加上个月的日期
            for i in range(first_day):
                day = days_in_prev_month - first_day + i + 1
                date_tuple = (prev_year, prev_month, day)
                date_str = format_date(*date_tuple)
                
                # 尝试重用按钮
                if date_tuple in old_buttons:
                    btn = old_buttons[date_tuple]
                    btn.is_current_month = False
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.setText(f"{day}")
                    del old_buttons[date_tuple]
                else:
                    # 创建新按钮
                    btn = CalendarDayButton(
                        str(day), date_tuple, False, 
                        parent=self, calendar_window=self
                    )
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.clicked.connect(lambda checked, d=date_tuple, b=btn: self.on_day_clicked(d, b))
                
                self.calendar_grid.addWidget(btn, i // 7, i % 7)
                self.calendar_buttons[date_tuple] = btn
            
            # 添加当月的日期
            for i in range(days_in_month):
                day = i + 1
                date_tuple = (year, month, day)
                date_str = format_date(*date_tuple)
                
                # 检查是否为节假日
                is_holiday = self.holiday_manager.get_holiday(year, month, day) is not None
                
                # 获取农历信息
                lunar_info = None
                try:
                    lunar_info = get_lunar_info(year, month, day)
                except Exception:
                    pass
                
                # 构建按钮文本（公历和农历/节假日）
                button_text = f"{day}"
                
                # 检查是否为节假日
                holiday_name = None
                is_holiday_first_day = False
                
                if is_holiday:
                    # 获取节假日名称
                    holiday_name = self.holiday_manager.get_holiday(year, month, day)
                    
                    if holiday_name:
                        # 处理补班情况：如果名称以"补班"结尾，则只显示"补班"
                        if holiday_name.endswith('补班'):
                            holiday_name = '补班'
                        # 移除'节'字
                        elif holiday_name.endswith('节'):
                            holiday_name = holiday_name[:-1]
                        
                        # 检查是否是节假日的第一天 - 优化逻辑
                        current_holiday = holiday_name
                        
                        # 检查前一天是否属于同一个节假日
                        prev_date = QDate(year, month, day).addDays(-1)
                        prev_holiday = None
                        try:
                            # 尝试获取前一天的节假日信息
                            prev_holiday = self.holiday_manager.get_holiday(prev_date.year(), prev_date.month(), prev_date.day())
                        except Exception:
                            pass
                        
                        # 获取当前节假日的完整名称（包含可能的"节"字）
                        # 先检查当前日期的完整节假日信息
                        full_holiday_name = self.holiday_manager.get_holiday(year, month, day)
                        
                        # 判断逻辑优化：
                        # 1. 前一天不是任何节假日，则当天是当前节假日的第一天
                        # 2. 即使前一天是另一个节假日，只要不是当前这个节假日，当天也是当前节假日的第一天
                        # 这解决了节假日重叠的情况，如国庆期间有中秋
                        is_holiday_first_day = False
                        if prev_holiday is None:
                            is_holiday_first_day = True
                        elif full_holiday_name and not (prev_holiday == full_holiday_name or prev_holiday == current_holiday):
                            # 前一天是另一个节假日，或者前一天的节假日与当前不同
                            is_holiday_first_day = True
                        
                        # 对于未来节假日，添加预测标识
                        if year > self.current_display_date.year():
                            holiday_name = f"{holiday_name}(预测)"
                
                # 关键修改：只有节假日的第一天显示节假日名称，其他天显示农历
                if is_holiday_first_day and holiday_name:
                    button_text += f"\n{holiday_name}"
                elif lunar_info:
                    # 无论是否为节假日，只要不是第一天就显示农历
                    if lunar_info.day == 1:
                        button_text += f"\n{lunar_info.month_name}"
                    else:
                        button_text += f"\n{lunar_info.day_name}"
                
                # 尝试重用按钮
                if date_tuple in old_buttons:
                    btn = old_buttons[date_tuple]
                    btn.is_current_month = True
                    btn.is_holiday = is_holiday
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.setText(button_text)
                    del old_buttons[date_tuple]
                else:
                    # 创建新按钮
                    btn = CalendarDayButton(
                        button_text, date_tuple, True, is_holiday,
                        parent=self, calendar_window=self
                    )
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.clicked.connect(lambda checked, d=date_tuple, b=btn: self.on_day_clicked(d, b))
                
                # 设置星盘标记
                if self.chart1_date == date_tuple:
                    btn.chart_type = 1
                elif self.chart2_date == date_tuple:
                    btn.chart_type = 2
                else:
                    btn.chart_type = 0
                
                position = first_day + i
                self.calendar_grid.addWidget(btn, position // 7, position % 7)
                self.calendar_buttons[date_tuple] = btn
                
                # 标记选中日期
                if date_tuple == self.selected_date:
                    btn.is_selected = True
                    btn.update_style()
            
            # 添加下个月的日期填充
            next_day = 1
            for i in range(first_day + days_in_month, 42):  # 最多显示6行7列
                date_tuple = (next_year, next_month, next_day)
                date_str = format_date(*date_tuple)
                
                # 尝试重用按钮
                if date_tuple in old_buttons:
                    btn = old_buttons[date_tuple]
                    btn.is_current_month = False
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.setText(f"{next_day}")
                    del old_buttons[date_tuple]
                else:
                    # 创建新按钮
                    btn = CalendarDayButton(
                        str(next_day), date_tuple, False,
                        parent=self, calendar_window=self
                    )
                    btn.is_today = (date_tuple == today_tuple)
                    btn.has_todo = (date_str in self.todo_dates)
                    btn.clicked.connect(lambda checked, d=date_tuple, b=btn: self.on_day_clicked(d, b))
                
                self.calendar_grid.addWidget(btn, i // 7, i % 7)
                self.calendar_buttons[date_tuple] = btn
                next_day += 1
            
            # 更新所有按钮样式
            for btn in self.calendar_buttons.values():
                btn.update_style()
            
            # 删除未使用的按钮
            for btn in old_buttons.values():
                btn.deleteLater()
            
            # 更新日期信息
            self.update_date_info()
        except Exception as e:
            print(f"更新日历失败: {str(e)}")
    
    def on_day_clicked(self, date: Tuple[int, int, int], button: CalendarDayButton):
        """处理日期点击事件"""
        try:
            # 清除所有按钮的选中状态
            for btn in self.calendar_buttons.values():
                if btn.is_selected:
                    btn.is_selected = False
                    btn.update_style()
            
            # 设置新的选中状态
            self.selected_date = date
            button.is_selected = True
            button.update_style()
            
            # 保存上次选中的按钮引用
            self._last_selected_button = button
            
            # 更新日期信息
            self.update_date_info()
            
            # 如果待办事项面板可见，刷新待办事项列表
            if self.components['todo']['visible']:
                self._refresh_todo_list()
        except Exception as e:
            print(f"日期点击处理失败: {str(e)}")
    
    def update_date_info(self):
        """更新日期信息显示"""
        try:
            year, month, day = self.selected_date
            date_str = format_date(year, month, day)
            
            # 构建信息文本
            info_text = [f"日期: {date_str}"]
            
            # 添加农历信息
            lunar_info = get_lunar_info(year, month, day)
            if lunar_info:
                info_text.append(f"农历: {lunar_info.month_name}{lunar_info.day_name}")
            
            # 添加节假日信息
            holiday = self.holiday_manager.get_holiday(year, month, day)
            if holiday:
                info_text.append(f"节假日: {holiday}")
            
            # 更新显示
            self.date_info_label.setText("\n".join(info_text))
        except Exception:
            # 静默错误处理
            pass
    
    def _refresh_todo_list(self):
        """刷新待办事项列表"""
        try:
            self.todo_list_widget.clear()
            todo_items = TodoManager.load_todos()
            
            for item in todo_items:
                status = "完成" if item.status == "1" else "未完成"
                display_text = f"{item.date} - {item.content} ({status})"
                list_item = QListWidgetItem(display_text)
                
                # 已完成的项设置为灰色
                if item.status == "1":
                    list_item.setForeground(QColor(128, 128, 128))
                
                self.todo_list_widget.addItem(list_item)
                
            print(f"待办事项列表刷新完成，共 {len(todo_items)} 条")
        except Exception as e:
            print(f"刷新待办事项列表失败: {str(e)}")
    
    def _add_todo_item(self):
        """添加待办事项"""
        try:
            # 优先使用日期选择器中的日期
            selected_date = self.todo_date_edit.date()
            year = selected_date.year()
            month = selected_date.month()
            day = selected_date.day()
            default_date = format_date(year, month, day)
            
            # 获取输入框中的内容
            content = self.todo_content_edit.text().strip()
            
            if not content:
                # 内容为空时，使用输入对话框
                content, ok = QInputDialog.getText(self, "添加待办事项", "请输入待办内容:")
                
                if not ok or not content.strip():
                    return
                
                content = content.strip()
            
            # 加载现有待办事项
            todo_items = TodoManager.load_todos()
            
            # 添加新待办事项
            todo_items.append(TodoItem(
                date=default_date,
                content=content,
                status="0"  # 未完成
            ))
            
            # 保存
            TodoManager.save_todos(todo_items)
            
            # 清空输入框
            self.todo_content_edit.clear()
            
            # 刷新列表
            self._refresh_todo_list()
            
            # 更新日历上的待办标记
            self.update_calendar()
            
            QMessageBox.information(self, "成功", "待办事项添加成功")
        except Exception as e:
            print(f"添加待办事项失败: {str(e)}")
    
    def _complete_todo_item(self):
        """标记待办事项为已完成"""
        try:
            current_item = self.todo_list_widget.currentItem()
            if not current_item:
                QMessageBox.warning(self, "警告", "请先选择一个待办事项")
                return
            
            # 获取待办事项列表
            todo_items = TodoManager.load_todos()
            
            # 查找并更新选中的项
            item_text = current_item.text()
            for item in todo_items:
                if f"{item.date} - {item.content} (未完成)" == item_text:
                    item.status = "1"  # 标记为已完成
                    break
            
            # 保存
            TodoManager.save_todos(todo_items)
            
            # 刷新列表
            self._refresh_todo_list()
            
            # 更新日历上的待办标记
            self.update_calendar()
            
            QMessageBox.information(self, "成功", "待办事项已标记为完成")
        except Exception as e:
            print(f"标记待办事项完成失败: {str(e)}")
    
    def _clear_todo_list(self):
        """清空待办事项列表"""
        try:
            # 确认对话框
            reply = QMessageBox.question(
                self, '确认清空', '确定要清空所有待办事项吗？',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                # 清空待办事项
                TodoManager.save_todos([])
                
                # 刷新列表
                self._refresh_todo_list()
                
                # 更新日历上的待办标记
                self.update_calendar()
                
                QMessageBox.information(self, "成功", "所有待办事项已清空")
        except Exception as e:
            print(f"清空待办事项失败: {str(e)}")
    
    # 星盘相关方法
    def _on_date_time1_changed(self, text: str):
        """当星图1日期时间变更时更新日历标记"""
        try:
            if text and ' ' in text:
                date_part = text.split(' ', 1)[0]
                if '-' in date_part:
                    parts = date_part.split('-')
                    if len(parts) == 3:
                        # 更新chart1_date
                        year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                        self.chart1_date = (year, month, day)
                        self.update_chart_marks()
        except Exception:
            # 静默错误处理
            pass
    
    def _on_date_time2_changed(self, text: str):
        """当星图2日期时间变更时更新日历标记"""
        try:
            if text and ' ' in text:
                date_part = text.split(' ', 1)[0]
                if '-' in date_part:
                    parts = date_part.split('-')
                    if len(parts) == 3:
                        # 更新chart2_date
                        year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                        self.chart2_date = (year, month, day)
                        self.update_chart_marks()
        except Exception:
            # 静默错误处理
            pass
    
    def set_chart_date(self, chart_type: str, date: Tuple[int, int, int]):
        """设置星图日期"""
        try:
            if chart_type == 'chart1':
                self.chart1_date = date
                # 更新输入框
                year, month, day = date
                current_text = self.date_time1_edit.text()
                time_part = " 12:00" if ' ' not in current_text else ' ' + current_text.split(' ', 1)[1]
                self.date_time1_edit.setText(f"{year}-{month:02d}-{day:02d}{time_part}")
            elif chart_type == 'chart2':
                self.chart2_date = date
                # 更新输入框
                year, month, day = date
                current_text = self.date_time2_edit.text()
                time_part = " 12:00" if ' ' not in current_text else ' ' + current_text.split(' ', 1)[1]
                self.date_time2_edit.setText(f"{year}-{month:02d}-{day:02d}{time_part}")
            
            # 更新标记
            self.update_chart_marks()
            
            # 更新星盘
            if hasattr(self, 'on_calculate_chart'):
                self.on_calculate_chart()
        except Exception:
            # 静默错误处理
            pass
    
    def update_chart_marks(self):
        """更新日历上的星图标记"""
        try:
            # 只更新需要变更的按钮
            # 1. 重置之前标记过的按钮
            prev_marked_dates = set()
            if hasattr(self, '_prev_chart1_date') and self._prev_chart1_date in self.calendar_buttons:
                prev_marked_dates.add(self._prev_chart1_date)
            if hasattr(self, '_prev_chart2_date') and self._prev_chart2_date in self.calendar_buttons:
                prev_marked_dates.add(self._prev_chart2_date)
            
            # 2. 获取当前需要标记的按钮
            current_marked_dates = set()
            if self.chart1_date and self.chart1_date in self.calendar_buttons:
                current_marked_dates.add(self.chart1_date)
            if self.chart2_date and self.chart2_date in self.calendar_buttons:
                current_marked_dates.add(self.chart2_date)
            
            # 3. 合并所有需要更新的日期
            all_update_dates = prev_marked_dates.union(current_marked_dates)
            
            # 4. 只更新需要变化的按钮
            for date in all_update_dates:
                if date in self.calendar_buttons:
                    btn = self.calendar_buttons[date]
                    # 重置chart_type
                    btn.chart_type = 0
                    
                    # 设置新的chart_type
                    if date == self.chart1_date:
                        btn.chart_type = 1
                    elif date == self.chart2_date:
                        btn.chart_type = 2
                    
                    # 更新样式并强制重绘
                    btn.update_style()
                    btn.update()  # 强制重绘，确保标记立即更新显示
            
            # 5. 保存当前状态以供下次比较
            self._prev_chart1_date = self.chart1_date
            self._prev_chart2_date = self.chart2_date
            
        except Exception:
            # 静默错误处理
            pass
    
    def on_calculate_chart(self):
        """计算并显示星盘"""
        try:
            if not self.calculator or not self.chart_widget:
                return
            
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
            try:
                self.calculator.update_location(lat, lon)
                self.calculator.update_house_system(house_system)
            except AttributeError:
                # 兼容旧的方法名
                self.calculator.set_location(lon, lat)
                self.calculator.set_house_system(house_system)
            
            # 更新相位设置
            if hasattr(self.chart_widget, 'set_aspect_settings'):
                self.chart_widget.set_aspect_settings(show_aspects, aspect_orb)
            
            # 根据模式计算数据
            is_transit = mode == "行运盘模式"
            if is_transit:
                try:
                    natal_data, transit_data = self.calculator.calculate_transit_chart(date_time1, date_time2)
                    self.chart_widget.set_data(natal_data, transit_data)
                except AttributeError:
                    # 兼容旧的方法名
                    natal_data = self.calculator.calculate_positions(date_time1)
                    transit_data = self.calculator.calculate_positions(date_time2)
                    self.chart_widget.set_chart_data(natal_data, transit_data, is_transit)
                
                # 更新信息显示（如果info_display存在）
                if hasattr(self, 'info_display'):
                    self.info_display.setPlainText(
                        f"星盘类型：行运盘\n"\
                        f"出生时间：{date_time1}\n"\
                        f"行运时间：{date_time2}\n"\
                        f"地点：未知 ({lat}, {lon})\n"\
                        f"宫位系统：{house_system}\n"\
                        f"显示相位：{show_aspects}\n"\
                        f"相位容许度：{aspect_orb}°"
                    )
            else:  # 单星盘模式
                try:
                    chart_data = self.calculator.calculate_chart(date_time1)
                    self.chart_widget.set_data(chart_data, None)
                except AttributeError:
                    # 兼容旧的方法名
                    chart_data = self.calculator.calculate_positions(date_time1)
                    self.chart_widget.set_chart_data(chart_data, None, is_transit)
                
                # 更新信息显示（如果info_display存在）
            if hasattr(self, 'info_display'):
                self.info_display.setPlainText(
                    f"星盘类型：单星盘\n"\
                    f"时间：{date_time1}\n"\
                    f"地点：未知 ({lat}, {lon})\n"\
                    f"宫位系统：{house_system}\n"\
                    f"显示相位：{show_aspects}\n"\
                    f"相位容许度：{aspect_orb}°"
                )
        except Exception as e:
            print(f"星盘计算失败: {str(e)}")
            # 静默处理信息显示错误，避免影响主要功能
    
    def _on_mode_changed(self):
        """处理星盘模式变化"""
        try:
            is_single = self.mode_combo.currentText() == "单星盘模式"
            # 在单星盘模式下隐藏星盘2的参数
            if hasattr(self, 'star_chart2_label'):
                self.star_chart2_label.setVisible(not is_single)
            if hasattr(self, 'date_time2_edit'):
                self.date_time2_edit.setVisible(not is_single)
            
            # 模式改变后自动计算
            self.on_calculate_chart()
        except Exception:
            # 静默错误处理
            pass
    
    def _on_date_time1_changed(self, text):
        """处理星盘1时间变化"""
        try:
            # 自动计算
            self.on_calculate_chart()
        except Exception:
            # 静默错误处理
            pass
    
    def _on_date_time2_changed(self, text):
        """处理星盘2时间变化"""
        try:
            # 只有在行运盘模式下才自动计算
            if self.mode_combo.currentText() == "行运盘模式":
                self.on_calculate_chart()
        except Exception:
            # 静默错误处理
            pass
    
    def _on_params_changed(self):
        """处理其他参数变化"""
        try:
            # 自动计算
            self.on_calculate_chart()
        except Exception:
            # 静默错误处理
            pass
        except Exception as e:
            print(f"星盘计算失败: {str(e)}")
            # 静默处理信息显示错误，避免影响主要功能
    
    def on_reset_chart(self):
        """重置星盘参数"""
        try:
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
            
            # 重置日历标记
            self.chart1_date = None
            self.chart2_date = None
            self.update_chart_marks()
        except Exception:
            # 静默错误处理
            pass


# ---------------------- 主窗口 ----------------------
class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("天文日历")
        self.setGeometry(100, 100, 900, 700)
        
        # 创建中心部件
        self.date_tool = DateTool(self)
        self.setCentralWidget(self.date_tool)
        
        # 创建菜单栏
        self._init_menu_bar()
    
    def _init_menu_bar(self):
        """初始化菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 布局菜单
        layout_menu = menubar.addMenu("布局")
        
        # 日历菜单项
        self.calendar_action = QAction("日历", self)
        self.calendar_action.setCheckable(True)
        self.calendar_action.setChecked(True)
        self.calendar_action.triggered.connect(self._on_layout_change)
        layout_menu.addAction(self.calendar_action)
        
        # 天文菜单项
        self.astronomy_action = QAction("天文", self)
        self.astronomy_action.setCheckable(True)
        self.astronomy_action.setChecked(True)
        self.astronomy_action.triggered.connect(self._on_layout_change)
        layout_menu.addAction(self.astronomy_action)
        
        # 待办菜单项
        self.todo_action = QAction("待办", self)
        self.todo_action.setCheckable(True)
        self.todo_action.setChecked(False)
        self.todo_action.triggered.connect(self._on_layout_change)
        layout_menu.addAction(self.todo_action)
        
        # 其它功能菜单
        other_menu = menubar.addMenu("其它功能")
        
        # 计算标记1与标记2相差的天数
        calc_days_action = QAction("计算标记1与标记2相差的天数", self)
        calc_days_action.triggered.connect(self._calculate_days_diff)
        other_menu.addAction(calc_days_action)
        
        # 天气获取
        weather_action = QAction("天气获取", self)
        weather_action.triggered.connect(self._fetch_weather_from_menu)
        other_menu.addAction(weather_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _on_layout_change(self):
        """处理布局菜单的勾选状态变化"""
        # 通知DateTool更新布局
        if hasattr(self.date_tool, 'update_layout'):
            calendar_visible = self.calendar_action.isChecked()
            astronomy_visible = self.astronomy_action.isChecked()
            todo_visible = self.todo_action.isChecked()
            self.date_tool.update_layout(calendar_visible, astronomy_visible, todo_visible)
    
    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self, "关于",
            "天文日历 v1.0\n\n一个集成日历、待办事项和占星功能的应用。"
        )
    
    def _calculate_days_diff(self):
        """计算标记1与标记2相差的天数"""
        try:
            if hasattr(self.date_tool, 'chart1_date') and hasattr(self.date_tool, 'chart2_date'):
                date1 = self.date_tool.chart1_date
                date2 = self.date_tool.chart2_date
                
                if date1 and date2:
                    # 转换为QDate对象进行计算
                    qdate1 = QDate(*date1)
                    qdate2 = QDate(*date2)
                    
                    # 计算天数差
                    days_diff = qdate1.daysTo(qdate2)
                    
                    # 格式化日期显示
                    date1_str = f"{date1[0]}年{date1[1]}月{date1[2]}日"
                    date2_str = f"{date2[0]}年{date2[1]}月{date2[2]}日"
                    
                    # 构建友好的结果信息
                    result_text = f"标记1 (星盘1): {date1_str}\n"
                    result_text += f"标记2 (星盘2): {date2_str}\n"
                    result_text += f"相差天数: {abs(days_diff)}天\n"
                    
                    if days_diff > 0:
                        result_text += f"标记2比标记1晚 {days_diff} 天"
                    elif days_diff < 0:
                        result_text += f"标记1比标记2晚 {abs(days_diff)} 天"
                    else:
                        result_text += "两天是同一天"
                    
                    # 显示结果
                    QMessageBox.information(self, "日期相差天数计算结果", result_text)
                else:
                    # 明确提示用户如何设置标记
                    missing_marks = []
                    if not date1:
                        missing_marks.append("标记1")
                    if not date2:
                        missing_marks.append("标记2")
                    
                    QMessageBox.information(
                        self, 
                        "提示", 
                        f"请在日历中为{', '.join(missing_marks)}设置日期\n\n"
                        f"设置方法：在日历中右键点击日期，选择'作为星图1'或'作为星图2'"
                    )
        except Exception as e:
            QMessageBox.critical(self, "计算失败", f"计算天数差失败: {str(e)}")
    
    def _fetch_weather_from_menu(self):
        """从菜单获取天气信息并弹出窗口显示"""
        try:
            # 获取城市列表
            city_map = {
                "北京": "101010100", "上海": "101020100", "广州": "101280101",
                "深圳": "101280601", "杭州": "101210101", "成都": "101270101",
                "郑州": "101180101"
            }
            
            # 获取默认城市
            default_city = "北京"
            if hasattr(self.date_tool, 'city_combo'):
                default_city = self.date_tool.city_combo.currentText()
            
            # 弹出城市选择对话框
            city, ok = QInputDialog.getItem(
                self, 
                "选择城市", 
                "请选择要查询天气的城市:", 
                list(city_map.keys()), 
                list(city_map.keys()).index(default_city),
                editable=False
            )
            
            if not ok or not city:
                return
            
            # 显示等待提示
            self._weather_wait_dialog = QMessageBox(self)
            self._weather_wait_dialog.setWindowTitle("请稍候")
            self._weather_wait_dialog.setText(f"正在获取{city}的天气信息，请稍候...")
            self._weather_wait_dialog.setStandardButtons(QMessageBox.NoButton)
            
            # 创建天气获取线程
            self._weather_fetcher = WeatherFetcher(city)
            self._weather_fetcher.finished.connect(lambda info, c=city: self._on_weather_fetch_finished(info, c))
            
            # 显示等待对话框并启动线程
            self._weather_wait_dialog.show()
            self._weather_fetcher.start()
            
        except Exception as e:
            # 异常情况下也确保关闭对话框
            if hasattr(self, '_weather_wait_dialog') and self._weather_wait_dialog:
                self._weather_wait_dialog.hide()
                self._weather_wait_dialog.close()
                self._weather_wait_dialog.deleteLater()
                del self._weather_wait_dialog
            # 清理线程引用
            if hasattr(self, '_weather_fetcher'):
                self._weather_fetcher.stop()
                del self._weather_fetcher
            QMessageBox.critical(self, "错误", f"天气查询功能错误: {str(e)}")
    
    def _on_weather_fetch_finished(self, weather_info, city):
        """天气信息获取完成的回调函数"""
        try:
            # 确保在主线程中关闭对话框
            if hasattr(self, '_weather_wait_dialog') and self._weather_wait_dialog:
                # 强制关闭对话框
                self._weather_wait_dialog.hide()  # 先隐藏
                self._weather_wait_dialog.close()  # 再关闭
                # 确保对话框被完全销毁
                self._weather_wait_dialog.deleteLater()
                # 清理引用
                del self._weather_wait_dialog
            
            # 检查是否为错误信息
            if weather_info.startswith("天气获取线程错误:") or weather_info.startswith("天气查询失败："):
                QMessageBox.critical(self, "获取失败", f"获取天气信息失败: {weather_info}")
            else:
                # 弹出窗口显示结果
                QMessageBox.information(self, f"{city}天气信息", weather_info)
            
            # 清理线程引用
            if hasattr(self, '_weather_fetcher'):
                # 确保线程停止
                self._weather_fetcher.stop()
                del self._weather_fetcher
        except Exception as e:
            QMessageBox.critical(self, "错误", f"处理天气信息失败: {str(e)}")


# ---------------------- 应用入口 ----------------------
def main():
    """应用入口函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("天文日历")
    
    # 设置全局样式
    app.setStyle("Fusion")
    
    # 启动应用
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
