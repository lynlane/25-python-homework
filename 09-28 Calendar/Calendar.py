import sys
import json
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QTextEdit, QGridLayout,
                             QDateEdit, QListWidget, QListWidgetItem, QMessageBox,
                             QLineEdit, QInputDialog)
from PyQt5.QtCore import QDate, Qt, QThread, pyqtSignal, QUrl, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QColor, QPainter, QBrush
from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
import os

# 全局锁，用于保护共享资源访问
resource_lock = QMutex()


# ---------------------- 核心功能实现 ----------------------
def is_leap(x1, x2, x3):
    """基于特征判断是否为闰年的神经网络实现"""
    return 1 * x1 - 1 * x2 + 2 * x3 >= 1


def get_leap_status(year):
    """根据年份计算x1/x2/x3，判断是否为闰年"""
    x1 = 1 if year % 4 == 0 else 0
    x2 = 1 if year % 100 == 0 else 0
    x3 = 1 if year % 400 == 0 else 0
    return is_leap(x1, x2, x3), (x1, x2, x3)


def get_lunar_info(year, month, day):
    """获取指定日期的农历信息，添加异常捕获和简化处理"""
    try:
        print(f"[get_lunar_info] 尝试获取 {year}-{month}-{day} 的农历信息")
        # 尝试导入lunar-python库
        from lunar_python import Lunar, Solar

        # 使用锁保护库调用
        with QMutexLocker(resource_lock):
            solar = Solar.fromYmd(year, month, day)
            lunar = solar.getLunar()
            result = {
                "month": lunar.getMonth(),
                "day": lunar.getDay(),
                "month_name": lunar.getMonthInChinese(),
                "day_name": lunar.getDayInChinese(),
                "is_first_day": lunar.getDay() == 1
            }
        print(f"[get_lunar_info] 成功获取 {year}-{month}-{day} 的农历信息")
        return result
    except ImportError:
        print(f"[get_lunar_info] 未安装lunar-python库，无法获取农历信息")
        return None
    except Exception as e:
        print(f"[get_lunar_info] 获取 {year}-{month}-{day} 的农历信息失败: {str(e)}")
        # 失败时返回简化的默认值，避免程序崩溃
        return {
            "month": 0,
            "day": 0,
            "month_name": "",
            "day_name": "",
            "is_first_day": False
        }


# ---------------------- 未来年份节假日预设规则 ----------------------
def get_future_holiday(year, month, day):
    """对于未来年份，根据预设规则生成节假日信息"""
    print(f"[get_future_holiday] 检查 {year}-{month}-{day} 的未来节假日")
    try:
        # 元旦：1月1日
        if month == 1 and day == 1:
            print(f"[get_future_holiday] {year}-{month}-{day} 是元旦")
            return "元旦"

        # 劳动节：5月1日
        if month == 5 and day == 1:
            print(f"[get_future_holiday] {year}-{month}-{day} 是劳动节")
            return "劳动节"

        # 国庆节：10月1日
        if month == 10 and day == 1:
            print(f"[get_future_holiday] {year}-{month}-{day} 是国庆节")
            return "国庆节"

        print(f"[get_future_holiday] {year}-{month}-{day} 不是节假日")
        return None
    except Exception as e:
        print(f"[get_future_holiday] 错误: {str(e)}")
        return None


# ---------------------- 天气功能实现 ----------------------
def get_weather(city):
    """爬取中国天气网指定城市的实时天气"""
    print(f"[get_weather] 尝试获取 {city} 的天气信息")
    try:
        city_map = {
            "北京": "101010100", "上海": "101020100", "广州": "101280101",
            "深圳": "101280601", "杭州": "101210101", "成都": "101270101"
        }

        if city not in city_map:
            msg = f"暂不支持查询{city}的天气，目前支持：{', '.join(city_map.keys())}"
            print(f"[get_weather] {msg}")
            return msg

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

        result = f"{city}实时天气：\n温度：{temp}\n状况：{weather}\n风向风力：{wind}"
        print(f"[get_weather] 成功获取 {city} 的天气信息")
        return result
    except ImportError:
        return "未安装必要库(bs4或requests)，无法获取天气"
    except Exception as e:
        error_msg = f"天气查询失败：{str(e)}"
        print(f"[get_weather] {error_msg}")
        return error_msg


# 天气获取线程
class WeatherFetcher(QThread):
    finished = pyqtSignal(str)

    def __init__(self, city):
        super().__init__()
        self.city = city
        self.is_running = True
        print(f"[WeatherFetcher] 初始化天气获取线程，目标城市: {city}")

    def run(self):
        print(f"[WeatherFetcher] 开始获取 {self.city} 天气")
        try:
            if self.is_running:
                weather_info = get_weather(self.city)
                self.finished.emit(weather_info)
        except Exception as e:
            self.finished.emit(f"天气获取线程错误: {str(e)}")
        print(f"[WeatherFetcher] 完成获取 {self.city} 天气")

    def stop(self):
        """停止线程"""
        self.is_running = False


# ---------------------- 节假日API获取 ----------------------
class HolidayFetcher:
    def __init__(self, parent=None):
        self.parent = parent
        self.manager = QNetworkAccessManager()
        self.manager.finished.connect(self.on_reply_finished)
        self.holidays_cache = {}  # 缓存节假日数据 {(year, month, day): "节日名称"}
        self.requesting_years = set()  # 正在请求的年份，防止重复请求
        self.retry_queue = {}  # 重试队列 {year: retry_count}
        self.last_request_time = 0  # 上次请求时间，控制频率
        self.MIN_REQUEST_INTERVAL = 2  # 增加请求间隔，避免冲突
        self.current_year = QDate.currentDate().year()  # 当前年份
        self.mutex = QMutex()  # 线程安全锁
        print(f"[HolidayFetcher] 初始化节假日获取器，当前年份: {self.current_year}")

    def is_future_year(self, year):
        """判断是否为未来年份（未到的年份）"""
        with QMutexLocker(self.mutex):
            result = year > self.current_year
        print(f"[HolidayFetcher] 判断 {year} 是否为未来年份: {result}")
        return result

    def fetch_holidays(self, year):
        """获取指定年份的节假日数据，未来年份不发起请求"""
        print(f"[HolidayFetcher] 尝试获取 {year} 年节假日数据")

        # 未来年份不发起API请求
        if self.is_future_year(year):
            print(f"[HolidayFetcher] {year} 是未来年份，不发起请求")
            return

        # 检查缓存中是否已有该年份数据
        with QMutexLocker(self.mutex):
            has_year_data = any(key[0] == year for key in self.holidays_cache.keys())

        if has_year_data:
            print(f"[HolidayFetcher] {year} 年数据已在缓存中，无需重复请求")
            return

        # 检查是否正在请求或等待重试
        with QMutexLocker(self.mutex):
            in_request = year in self.requesting_years or year in self.retry_queue

        if in_request:
            print(f"[HolidayFetcher] {year} 年数据正在请求中或等待重试，跳过")
            return

        # 检查请求频率
        current_time = time.time()
        if current_time - self.last_request_time < self.MIN_REQUEST_INTERVAL:
            # 间隔太短，加入队列稍后重试
            with QMutexLocker(self.mutex):
                self.retry_queue[year] = 0
            print(f"[HolidayFetcher] 请求频率过高，将 {year} 加入重试队列")
            QTimer.singleShot(1000, self.process_retry_queue)
            return

        # 发起请求
        with QMutexLocker(self.mutex):
            self.requesting_years.add(year)
        self.last_request_time = current_time

        # 正确的API地址格式
        url = f"https://timor.tech/api/holiday/year/{year}/?type=Y"
        request = QNetworkRequest(QUrl(url))
        self.manager.get(request)
        print(f"[HolidayFetcher] 已发起 {year} 年节假日数据请求: {url}")

    def process_retry_queue(self):
        """处理重试队列"""
        print(f"[HolidayFetcher] 处理重试队列")
        with QMutexLocker(self.mutex):
            if not self.retry_queue:
                print(f"[HolidayFetcher] 重试队列为空")
                return

            year, retry_count = self.retry_queue.popitem()

        # 未来年份不重试
        if self.is_future_year(year):
            print(f"[HolidayFetcher] {year} 是未来年份，不重试")
            return

        if retry_count < 2:  # 减少重试次数，避免资源耗尽
            current_time = time.time()
            if current_time - self.last_request_time >= self.MIN_REQUEST_INTERVAL:
                print(f"[HolidayFetcher] 重试获取 {year} 年数据 (第 {retry_count + 1} 次)")
                self.fetch_holidays(year)
            else:
                with QMutexLocker(self.mutex):
                    self.retry_queue[year] = retry_count + 1
                print(f"[HolidayFetcher] 仍需等待，{year} 重试计数更新为 {retry_count + 1}")
                QTimer.singleShot(1000, self.process_retry_queue)
        else:
            print(f"[HolidayFetcher] 超过最大重试次数，放弃获取 {year} 年数据")

    def on_reply_finished(self, reply):
        """处理API返回结果"""
        print(f"[HolidayFetcher] 收到节假日API响应")
        # 从URL中提取年份
        year = None
        url_str = reply.url().toString()
        try:
            # 从URL中提取年份 (格式: .../year/2025/?...)
            year_str = url_str.split("/year/")[1].split("/")[0]
            year = int(year_str)
            print(f"[HolidayFetcher] 从URL提取年份: {year}")
        except (IndexError, ValueError):
            print(f"[HolidayFetcher] 无法从URL提取年份: {url_str}")
            reply.deleteLater()
            return

        # 移除请求中标记
        with QMutexLocker(self.mutex):
            if year in self.requesting_years:
                self.requesting_years.remove(year)
                print(f"[HolidayFetcher] 移除 {year} 的请求中标记")

        try:
            if reply.error() == QNetworkReply.NoError:
                data = reply.readAll().data()
                result = json.loads(data)
                print(f"[HolidayFetcher] {year} 年节假日API返回数据")

                if result.get("code") == 0:
                    holidays = result.get("holiday", {})
                    current_year = year  # 使用URL中的年份作为基准
                    count = 0

                    for date_key, info in holidays.items():
                        try:
                            # 尝试从info中获取完整日期
                            full_date = info.get("date")

                            # 如果没有完整日期，使用当前年份和date_key构建
                            if not full_date:
                                # 处理date_key可能是"MM-DD"格式
                                if len(date_key.split("-")) == 2:
                                    full_date = f"{current_year}-{date_key}"
                                else:
                                    full_date = date_key

                            # 确保日期格式正确
                            parts = full_date.split("-")
                            if len(parts) == 2:  # 仍然是MM-DD格式
                                y, m, d = current_year, int(parts[0]), int(parts[1])
                            elif len(parts) == 3:  # YYYY-MM-DD格式
                                y, m, d = map(int, parts)
                            else:
                                print(f"[HolidayFetcher] 无法解析的日期格式: {full_date}")
                                continue

                            # 存储到缓存，避免重复存储
                            with QMutexLocker(self.mutex):
                                if (y, m, d) not in self.holidays_cache:
                                    self.holidays_cache[(y, m, d)] = info.get("name", "")
                                    count += 1
                                    print(f"[HolidayFetcher] 解析节假日: {y}-{m}-{d} {info.get('name', '')}")

                        except (ValueError, TypeError) as e:
                            print(f"[HolidayFetcher] 解析日期失败: {full_date}, 错误: {str(e)}")
                            continue

                    print(f"[HolidayFetcher] 成功解析 {count} 个 {year} 年节假日数据")
                    if self.parent:
                        self.parent.update_calendar()
                else:
                    print(f"[HolidayFetcher] API返回错误: {result.get('msg', '未知错误')}")
            else:
                error_str = reply.errorString()
                print(f"[HolidayFetcher] 网络错误: {error_str}")

                # 处理 Too Many Requests 错误，加入重试队列
                if "Too Many Requests" in error_str and year:
                    print(f"[HolidayFetcher] 请求过于频繁，将 {year} 加入重试队列")
                    with QMutexLocker(self.mutex):
                        self.retry_queue[year] = 0
                    QTimer.singleShot(3000, self.process_retry_queue)  # 3秒后重试
        except Exception as e:
            print(f"[HolidayFetcher] 获取节假日数据失败: {str(e)}")
        finally:
            reply.deleteLater()

    def get_holiday(self, year, month, day):
        """获取指定日期的节假日"""
        print(f"[HolidayFetcher] 查询 {year}-{month}-{day} 的节假日")
        # 对于未来年份，使用预设规则
        if self.is_future_year(year):
            holiday = get_future_holiday(year, month, day)
            print(f"[HolidayFetcher] {year}-{month}-{day} 未来节假日: {holiday}")
            return holiday

        # 检查缓存中是否有该年份数据
        with QMutexLocker(self.mutex):
            has_year_data = any(key[0] == year for key in self.holidays_cache.keys())

        if not has_year_data:
            print(f"[HolidayFetcher] {year} 年数据不在缓存中，触发获取")
            self.fetch_holidays(year)

        with QMutexLocker(self.mutex):
            holiday = self.holidays_cache.get((year, month, day), None)
        print(f"[HolidayFetcher] {year}-{month}-{day} 节假日查询结果: {holiday}")
        return holiday


# ---------------------- 待办事项管理 ----------------------
TODO_FILE = "todo_list.txt"


def load_todo():
    """加载本地待办事项"""
    print(f"[Todo] 尝试加载待办事项: {TODO_FILE}")
    if not os.path.exists(TODO_FILE):
        print(f"[Todo] 待办事项文件不存在，返回空列表")
        return []
    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            items = [line.strip().split("|") for line in f if line.strip()]
        print(f"[Todo] 成功加载 {len(items)} 条待办事项")
        return items
    except Exception as e:
        print(f"[Todo] 加载待办事项失败: {str(e)}")
        return []


def save_todo(todo_list):
    """保存待办事项到本地文件"""
    print(f"[Todo] 尝试保存 {len(todo_list)} 条待办事项到 {TODO_FILE}")
    try:
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            for item in todo_list:
                f.write(f"{item[0]}|{item[1]}|{item[2]}\n")
        print(f"[Todo] 成功保存待办事项")
    except Exception as e:
        print(f"[Todo] 保存待办事项失败: {str(e)}")


def get_todo_dates():
    """获取所有有未完成待办事项的日期"""
    print(f"[Todo] 开始获取所有有未完成待办事项的日期")
    try:
        todo_items = load_todo()
        dates = set()
        for item in todo_items:
            # 只收集未完成的待办事项日期（状态为"0"）
            if len(item) >= 3 and item[2] == "0":
                dates.add(item[0])  # 收集日期字符串 "yyyy-MM-dd"
        print(f"[Todo] 有未完成待办事项的日期: {dates}")
        return dates
    except Exception as e:
        print(f"[Todo] 获取待办事项日期失败: {str(e)}")
        return set()


# ---------------------- GUI界面实现 ----------------------
class CalendarDayButton(QPushButton):
    """自定义日历日期按钮，采用之前版本的样式实现"""

    def __init__(self, text, date, is_current_month=True, is_holiday=False, parent=None):
        super().__init__(text, parent)
        self.date = date  # (year, month, day)
        self.is_current_month = is_current_month
        self.is_holiday = is_holiday
        self.is_selected = False
        self.is_today = False
        self.has_todo = False  # 是否有待办事项

        print(f"[CalendarDayButton] 创建按钮: {date}, 有待办事项: {self.has_todo}")

        # 设置样式
        self.setMinimumSize(80, 80)
        self.setMaximumSize(80, 80)
        self.update_style()

    def update_style(self):
        """更新按钮样式，采用之前版本的样式逻辑"""
        try:
            print(f"[CalendarDayButton] 更新 {self.date} 样式, 选中: {self.is_selected}")

            # 基础样式设置，与之前版本保持一致
            base_style = """
                QPushButton {
                    border-radius: 4px;
                    text-align: left;
                    padding: 5px;
                    font-size: 14px;
                }
                QPushButton:pressed {
                    background-color: #b8daff;
                }
            """

            # 基础样式 - 非当月日期置灰
            if not self.is_current_month:
                base_style += """
                    color: rgb(150, 150, 150);
                    border: 1px solid #ccc;
                    background-color: #f9f9f9;
                """
            else:
                base_style += """
                    border: 1px solid #ccc;
                    background-color: white;
                """

            # 节假日标红
            if self.is_holiday:
                base_style += "color: rgb(255, 0, 0);"

            # 今日 - 稍浅的绿色背景和边框
            if self.is_today:
                base_style += """
                    background-color: #e6f4ea;
                    border: 2px solid #7ccc98;
                """

            # 选中日期 - 绿色背景和边框
            if self.is_selected:
                base_style += """
                    background-color: #d4edda;
                    border: 2px solid #28a745;
                """

            self.setStyleSheet(base_style)
            self.update()  # 触发重绘
        except Exception as e:
            print(f"[CalendarDayButton] 更新样式失败: {str(e)}")

    def paintEvent(self, event):
        """重写绘制事件，在右上角绘制红点表示待办事项"""
        try:
            # 先调用父类方法完成基本绘制
            super().paintEvent(event)

            # 如果有待办事项，绘制红点
            if self.has_todo:
                painter = QPainter(self)
                # 设置红点颜色
                painter.setBrush(QBrush(QColor(255, 59, 48)))  # #ff3b30
                painter.setPen(Qt.NoPen)

                # 计算红点位置（右上角）
                size = 8
                x = self.width() - size - 3  # 右边界减去大小和边距
                y = 3  # 上边界加边距

                # 绘制圆形红点
                painter.drawEllipse(x, y, size, size)
        except Exception as e:
            print(f"[CalendarDayButton] 绘制失败: {str(e)}")


class DateTool(QMainWindow):
    def __init__(self):
        try:
            super().__init__()
            # 基准日期固定为今日，无法更改
            self.today = QDate.currentDate()  # 今日日期，始终作为基准
            self.current_display_date = QDate.currentDate()  # 当前显示的月份
            self.current_city = "北京"  # 默认城市
            self.selected_date = None  # 当前选中的日期
            self.current_weather_info = "点击刷新天气按钮获取最新天气"
            self.todo_dates = get_todo_dates()  # 有未完成待办事项的日期集合
            self.weather_fetcher = None  # 天气获取线程

            print(f"[DateTool] 初始化日历工具，今日日期: {self.today.toString('yyyy-MM-dd')}")

            # 初始化节假日获取器
            self.holiday_fetcher = HolidayFetcher(self)

            self.init_ui()

            # 获取当前年份和下一年的节假日数据（未来年份不会实际发起请求）
            current_year = self.today.year()
            self.holiday_fetcher.fetch_holidays(current_year)
        except Exception as e:
            print(f"[DateTool] 初始化失败: {str(e)}")
            QMessageBox.critical(None, "初始化失败", f"程序初始化错误: {str(e)}")

    def init_ui(self):
        """初始化界面"""
        try:
            print(f"[DateTool] 开始初始化界面")
            self.setWindowTitle("Calendar")
            self.setGeometry(100, 100, 500, 700)

            # 创建主部件和布局
            central_widget = QWidget()
            self.setCentralWidget(central_widget)

            # 创建标签页
            self.tabs = QTabWidget()
            self.tabs.currentChanged.connect(self.on_tab_changed)  # 监听标签页切换
            central_layout = QVBoxLayout(central_widget)
            central_layout.addWidget(self.tabs)

            # 添加各个功能标签页
            self.create_calendar_tab()
            self.create_todo_tab()

            # 初始化数据
            self.update_calendar()
            self.refresh_todo_list()
            print(f"[DateTool] 界面初始化完成")
        except Exception as e:
            print(f"[DateTool] 界面初始化失败: {str(e)}")

    def create_calendar_tab(self):
        """创建日历标签页，包含天气信息"""
        try:
            print(f"[DateTool] 创建日历标签页")
            tab = QWidget()
            main_layout = QVBoxLayout(tab)

            # 1. 年月调整和城市选择区域
            top_layout = QHBoxLayout()

            # 年月调整按钮
            date_control_layout = QHBoxLayout()
            self.prev_year_btn = QPushButton("<< 上一年")
            self.prev_year_btn.clicked.connect(self.prev_year)
            date_control_layout.addWidget(self.prev_year_btn)

            self.prev_month_btn = QPushButton("< 上月")
            self.prev_month_btn.clicked.connect(self.prev_month)
            date_control_layout.addWidget(self.prev_month_btn)

            self.current_date_label = QLabel()
            self.current_date_label.setAlignment(Qt.AlignCenter)
            self.current_date_label.setFont(QFont("Arial", 14, QFont.Bold))
            date_control_layout.addWidget(self.current_date_label)

            self.next_month_btn = QPushButton("下月 >")
            self.next_month_btn.clicked.connect(self.next_month)
            date_control_layout.addWidget(self.next_month_btn)

            self.next_year_btn = QPushButton("下一年 >>")
            self.next_year_btn.clicked.connect(self.next_year)
            date_control_layout.addWidget(self.next_year_btn)

            top_layout.addLayout(date_control_layout)
            top_layout.addStretch()

            # 城市选择
            city_layout = QHBoxLayout()
            self.city_label = QLabel(f"当前城市: {self.current_city}")
            city_layout.addWidget(self.city_label)

            self.change_city_btn = QPushButton("切换城市")
            self.change_city_btn.clicked.connect(self.change_city)
            city_layout.addWidget(self.change_city_btn)

            self.refresh_weather_btn = QPushButton("刷新天气")
            self.refresh_weather_btn.clicked.connect(self.fetch_weather_async)
            city_layout.addWidget(self.refresh_weather_btn)

            top_layout.addLayout(city_layout)

            main_layout.addLayout(top_layout)

            # 2. 星期标题
            weekdays_layout = QHBoxLayout()
            weekdays = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"]
            for day in weekdays:
                label = QLabel(day)
                label.setAlignment(Qt.AlignCenter)
                label.setMinimumSize(80, 30)
                label.setMaximumSize(80, 30)
                label.setStyleSheet("background-color: #f0f0f0; border: 1px solid #ccc;")
                weekdays_layout.addWidget(label)
            main_layout.addLayout(weekdays_layout)

            # 3. 日历网格
            self.calendar_grid = QGridLayout()
            self.calendar_grid.setSpacing(5)
            main_layout.addLayout(self.calendar_grid)

            # 4. 今日日期显示
            self.today_label = QLabel()
            self.today_label.setAlignment(Qt.AlignCenter)
            self.today_label.setFont(QFont("Arial", 12))
            self.today_label.setStyleSheet("margin: 10px 0; padding: 5px; background-color: #f8f9fa;")
            main_layout.addWidget(self.today_label)

            # 5. 信息显示区域（包含日期信息和天气信息）
            self.info_display = QTextEdit()
            self.info_display.setReadOnly(True)
            self.info_display.setMinimumHeight(150)
            main_layout.addWidget(self.info_display)

            # 添加说明文本
            self.future_note = QLabel("注：未来年份的节假日为根据规则预测，实际可能有调整")
            self.future_note.setAlignment(Qt.AlignRight)
            self.future_note.setStyleSheet("color: #666; font-size: 10px; margin-top: 5px;")
            main_layout.addWidget(self.future_note)

            self.tabs.addTab(tab, "日历与天气")
            print(f"[DateTool] 日历标签页创建完成")
        except Exception as e:
            print(f"[DateTool] 创建日历标签页失败: {str(e)}")

    def create_todo_tab(self):
        """创建待办事项标签页"""
        try:
            print(f"[DateTool] 创建待办事项标签页")
            tab = QWidget()
            layout = QVBoxLayout(tab)

            # 待办事项输入区域
            input_layout = QHBoxLayout()

            self.todo_date_selector = QDateEdit(QDate.currentDate())
            self.todo_date_selector.setDisplayFormat("yyyy-MM-dd")
            input_layout.addWidget(self.todo_date_selector)

            self.todo_content = QLineEdit()
            self.todo_content.setPlaceholderText("输入待办事项内容")
            input_layout.addWidget(self.todo_content)

            self.add_todo_btn = QPushButton("添加")
            self.add_todo_btn.clicked.connect(self.add_todo_item)
            input_layout.addWidget(self.add_todo_btn)

            layout.addLayout(input_layout)

            # 待办事项列表
            self.todo_list = QListWidget()
            self.todo_list.itemDoubleClicked.connect(self.toggle_todo_status)
            layout.addWidget(self.todo_list)

            # 待办事项操作按钮
            btn_layout = QHBoxLayout()

            self.delete_todo_btn = QPushButton("删除选中项")
            self.delete_todo_btn.clicked.connect(self.delete_todo_item)
            btn_layout.addWidget(self.delete_todo_btn)

            self.clear_todo_btn = QPushButton("清空已完成")
            self.clear_todo_btn.clicked.connect(self.clear_completed_todo)
            btn_layout.addWidget(self.clear_todo_btn)

            layout.addLayout(btn_layout)

            self.tabs.addTab(tab, "待办事项")
            print(f"[DateTool] 待办事项标签页创建完成")
        except Exception as e:
            print(f"[DateTool] 创建待办事项标签页失败: {str(e)}")

    def on_tab_changed(self, index):
        """当标签页切换时调用"""
        try:
            print(f"[DateTool] 标签页切换至 {index}")
            # 如果切换到日历标签页，确保今日高亮并刷新待办标记
            if index == 0:
                self.update_calendar()
                # 确保今日被选中并高亮
                self.ensure_today_is_selected()
        except Exception as e:
            print(f"[DateTool] 标签页切换失败: {str(e)}")

    def ensure_today_is_selected(self):
        """确保今日日期被选中并高亮显示"""
        try:
            today_tuple = (self.today.year(), self.today.month(), self.today.day())
            print(f"[DateTool] 确保今日 {today_tuple} 被选中")

            # 清除之前的选中状态
            for i in range(self.calendar_grid.count()):
                item = self.calendar_grid.itemAt(i)
                if item:
                    btn = item.widget()
                    if isinstance(btn, CalendarDayButton) and btn.is_selected:
                        btn.is_selected = False
                        btn.update_style()

            # 查找今日按钮并选中
            for i in range(self.calendar_grid.count()):
                item = self.calendar_grid.itemAt(i)
                if item:
                    btn = item.widget()
                    if isinstance(btn, CalendarDayButton) and btn.date == today_tuple:
                        self.selected_date = today_tuple
                        btn.is_selected = True
                        btn.update_style()
                        self.on_day_clicked(today_tuple, btn)
                        break
        except Exception as e:
            print(f"[DateTool] 确保今日选中失败: {str(e)}")

    # 日历相关方法 - 采用之前版本的实现方式
    def update_calendar(self):
        """更新日历显示，采用之前版本的布局逻辑"""
        try:
            print(f"[DateTool] 开始更新日历，当前显示月份: {self.current_display_date.toString('yyyy-MM')}")
            # 刷新待办事项日期集合
            self.todo_dates = get_todo_dates()

            # 清空现有按钮
            while self.calendar_grid.count():
                item = self.calendar_grid.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()

            # 更新标题
            year = self.current_display_date.year()
            month = self.current_display_date.month()
            self.current_date_label.setText(f"{year}年 {month}月")

            # 获取当月第一天是星期几
            first_day = QDate(year, month, 1).dayOfWeek()
            first_day = 0 if first_day == 7 else first_day
            print(f"[DateTool] {year}年{month}月第一天是星期{first_day}")

            # 获取当月天数
            days_in_month = self.current_display_date.daysInMonth()
            print(f"[DateTool] {year}年{month}月有 {days_in_month} 天")

            # 获取上个月和下个月的年份和月份
            prev_month = month - 1 if month > 1 else 12
            prev_year = year if month > 1 else year - 1
            next_month = month + 1 if month < 12 else 1
            next_year = year if month < 12 else year + 1

            # 获取上个月的天数
            days_in_prev_month = QDate(prev_year, prev_month, 1).daysInMonth()

            # 今天的日期元组
            today_tuple = (self.today.year(), self.today.month(), self.today.day())

            # 添加上个月的尾巴
            print(f"[DateTool] 添加上个月({prev_year}年{prev_month}月)的尾巴日期")
            for i in range(first_day):
                day = days_in_prev_month - first_day + i + 1
                date = (prev_year, prev_month, day)
                is_holiday = False
                try:
                    is_holiday = self.holiday_fetcher.get_holiday(*date) is not None
                except:
                    pass

                is_today = date == today_tuple

                # 检查是否有未完成的待办事项
                date_str = f"{prev_year}-{prev_month:02d}-{day:02d}"
                has_todo = date_str in self.todo_dates
                print(f"[DateTool] 检查 {date_str} 待办事项: {has_todo}")

                # 获取农历信息
                lunar_info = get_lunar_info(*date)
                lunar_text = ""
                if lunar_info and lunar_info["day_name"]:
                    if lunar_info["is_first_day"]:
                        lunar_text = lunar_info["month_name"]
                    else:
                        lunar_text = lunar_info["day_name"]

                # 按钮文本：公历在上，农历在下
                btn_text = f"{day}\n{lunar_text}"

                # 如果是节假日，添加节假日名称
                try:
                    holiday_name = self.holiday_fetcher.get_holiday(*date)
                    if holiday_name:
                        btn_text += f"\n{holiday_name}"
                except:
                    pass

                # 创建按钮
                try:
                    btn = CalendarDayButton(btn_text, date, is_current_month=False, is_holiday=is_holiday)
                    btn.is_today = is_today
                    btn.has_todo = has_todo
                    btn.clicked.connect(lambda checked, d=date, b=btn: self.on_day_clicked(d, b))
                    btn.update_style()
                    self.calendar_grid.addWidget(btn, 0, i)
                except Exception as e:
                    print(f"[DateTool] 创建按钮 {date} 失败: {str(e)}")
                    # 创建一个简单的替代按钮
                    fallback_btn = QPushButton(str(day))
                    fallback_btn.setMinimumSize(80, 80)
                    self.calendar_grid.addWidget(fallback_btn, 0, i)

            # 添加当月的日期 - 采用之前版本的布局逻辑
            day_btn_map = {}
            print(f"[DateTool] 添加当月({year}年{month}月)的日期")
            for day in range(1, days_in_month + 1):
                try:
                    row = (first_day + day - 1) // 7
                    col = (first_day + day - 1) % 7
                    date = (year, month, day)

                    holiday_name = None
                    try:
                        holiday_name = self.holiday_fetcher.get_holiday(*date)
                    except:
                        pass

                    is_holiday = holiday_name is not None
                    is_today = date == today_tuple

                    # 检查是否有未完成的待办事项
                    date_str = f"{year}-{month:02d}-{day:02d}"
                    has_todo = date_str in self.todo_dates
                    print(f"[DateTool] 检查 {date_str} 待办事项: {has_todo}")

                    # 获取农历信息
                    lunar_info = get_lunar_info(*date)
                    lunar_text = ""
                    if lunar_info and lunar_info["day_name"]:
                        if lunar_info["is_first_day"]:  # 农历月首
                            lunar_text = lunar_info["month_name"]
                        else:  # 其他农历日期
                            lunar_text = lunar_info["day_name"]

                    # 构建按钮文本
                    btn_text = f"{day}\n{lunar_text}"

                    # 如果是节假日，显示节假日文字
                    if is_holiday:
                        # API只能获取当年和历史节假日，对于未来节假日是预测，所以添加"预测"标识
                        if year > self.today.year() :
                            display_holiday = f"{holiday_name}(预测)"
                        else:
                            display_holiday = holiday_name
                        btn_text += f"\n{display_holiday}"

                    # 创建按钮
                    btn = CalendarDayButton(btn_text, date, is_current_month=True, is_holiday=is_holiday)
                    btn.is_today = is_today
                    btn.has_todo = has_todo
                    btn.clicked.connect(lambda checked, d=date, b=btn: self.on_day_clicked(d, b))
                    self.calendar_grid.addWidget(btn, row, col)
                    day_btn_map[date] = btn
                except Exception as e:
                    print(f"[DateTool] 创建按钮 {year}-{month}-{day} 失败: {str(e)}")
                    # 创建一个简单的替代按钮
                    fallback_btn = QPushButton(str(day))
                    fallback_btn.setMinimumSize(80, 80)
                    self.calendar_grid.addWidget(fallback_btn, row, col)

            # 标记选中日期
            if self.selected_date:
                if self.selected_date in day_btn_map:
                    btn = day_btn_map[self.selected_date]
                    btn.is_selected = True
                    btn.update_style()

            # 更新今日日期显示
            self.today_label.setText(f"今日: {self.today.toString('yyyy年MM月dd日')}")

            # 如果没有选中日期，默认选中今天
            if not self.selected_date:
                self.selected_date = today_tuple
                if self.selected_date in day_btn_map:
                    btn = day_btn_map[self.selected_date]
                    btn.is_selected = True
                    btn.update_style()
                    self.on_day_clicked(self.selected_date, btn)

            print(f"[DateTool] 日历更新完成")
        except Exception as e:
            print(f"[DateTool] 更新日历失败: {str(e)}")
            QMessageBox.warning(self, "日历更新失败", f"无法更新日历: {str(e)}")

    def on_day_clicked(self, date, button):
        """处理日期点击事件 - 只更新日期信息，不触发天气获取"""
        try:
            print(f"[DateTool] 日期点击: {date}")
            # 清除之前的选中状态
            for i in range(self.calendar_grid.count()):
                item = self.calendar_grid.itemAt(i)
                if item:
                    btn = item.widget()
                    if isinstance(btn, CalendarDayButton) and btn.is_selected:
                        btn.is_selected = False
                        btn.update_style()

            # 设置新的选中状态
            self.selected_date = date
            button.is_selected = True
            button.update_style()

            # 只更新日期信息，不涉及天气获取
            self.update_date_info()
        except Exception as e:
            print(f"[DateTool] 日期点击处理失败: {str(e)}")

    def update_date_info(self):
        """仅更新日期信息，天气信息保持不变"""
        if not self.selected_date:
            return

        year, month, day = self.selected_date
        selected_date = QDate(year, month, day)

        # 计算与今日的差值
        days_diff = selected_date.daysTo(self.today)

        # 获取日期信息
        is_leap_year, (x1, x2, x3) = get_leap_status(year)
        holiday = None
        try:
            holiday = self.holiday_fetcher.get_holiday(year, month, day)
        except:
            pass
        holiday_display = holiday or "非法定节假日"

        # 获取农历信息
        lunar_info = get_lunar_info(year, month, day)
        lunar_display = "无法获取农历信息"
        if lunar_info and lunar_info["month_name"] and lunar_info["day_name"]:
            lunar_display = f"{lunar_info['month_name']}{lunar_info['day_name']}"

        # 处理天数差描述
        if days_diff > 0:
            day_desc = f"距离今日还有 {days_diff} 天"
        elif days_diff < 0:
            day_desc = f"距离今日已过去 {-days_diff} 天"
        else:
            day_desc = "该日期就是今日"

        # 格式化输出，包含当前天气信息（不更新，保持原样）
        week_day_map = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "日"}
        week_day = selected_date.dayOfWeek()

        output = f"""日期信息：{year}年{month}月{day}日 星期{week_day_map[week_day]} 【{lunar_display}】
闰年判断：{'是闰年' if is_leap_year else '非闰年'}
节假日：{holiday_display}
{day_desc}

{self.current_weather_info}
"""
        self.info_display.setText(output)

    def fetch_weather_async(self):
        """异步获取天气信息，仅在点击刷新按钮时触发"""
        try:
            print(f"[DateTool] 开始异步获取 {self.current_city} 天气")
            # 停止之前的天气获取线程
            if self.weather_fetcher and self.weather_fetcher.isRunning():
                self.weather_fetcher.stop()
                self.weather_fetcher.wait()

            # 显示加载状态
            self.current_weather_info = "正在获取天气信息..."
            self.update_date_info()

            # 创建并启动天气获取线程
            self.weather_fetcher = WeatherFetcher(self.current_city)
            self.weather_fetcher.finished.connect(self.on_weather_fetched)
            self.weather_fetcher.start()
        except Exception as e:
            print(f"[DateTool] 启动天气获取线程失败: {str(e)}")
            self.current_weather_info = f"天气获取失败: {str(e)}"
            self.update_date_info()

    def on_weather_fetched(self, weather_info):
        """天气信息获取完成后的回调"""
        try:
            print(f"[DateTool] 天气信息获取完成")
            self.current_weather_info = weather_info
            # 更新显示，保留当前日期信息，只更新天气部分
            self.update_date_info()
        except Exception as e:
            print(f"[DateTool] 处理天气信息失败: {str(e)}")

    def change_city(self):
        """切换城市 - 不自动刷新天气，需要用户手动点击刷新"""
        try:
            print(f"[DateTool] 准备切换城市")
            cities = ["北京", "上海", "广州", "深圳", "杭州", "成都"]
            city, ok = QInputDialog.getItem(self, "选择城市", "请选择城市:", cities, 0, False)
            if ok and city and city != self.current_city:
                self.current_city = city
                self.city_label.setText(f"当前城市: {self.current_city}")
                # 不自动刷新，提示用户需要手动刷新
                self.current_weather_info = f"已切换至{self.current_city}，请点击刷新天气按钮获取最新天气"
                self.update_date_info()
                print(f"[DateTool] 城市已切换至 {self.current_city}")
        except Exception as e:
            print(f"[DateTool] 切换城市失败: {str(e)}")

    def prev_month(self):
        """显示上个月"""
        try:
            print(f"[DateTool] 切换到上个月")
            self.current_display_date = self.current_display_date.addMonths(-1)
            # 获取该月份所在年份的节假日
            self.holiday_fetcher.fetch_holidays(self.current_display_date.year())
            self.update_calendar()
        except Exception as e:
            print(f"[DateTool] 切换到上个月失败: {str(e)}")

    def next_month(self):
        """显示下个月"""
        try:
            print(f"[DateTool] 切换到下个月")
            self.current_display_date = self.current_display_date.addMonths(1)
            # 获取该月份所在年份的节假日
            self.holiday_fetcher.fetch_holidays(self.current_display_date.year())
            self.update_calendar()
        except Exception as e:
            print(f"[DateTool] 切换到下个月失败: {str(e)}")

    def prev_year(self):
        """显示上一年"""
        try:
            print(f"[DateTool] 切换到上一年")
            self.current_display_date = self.current_display_date.addYears(-1)
            # 获取该年份的节假日
            self.holiday_fetcher.fetch_holidays(self.current_display_date.year())
            self.update_calendar()
        except Exception as e:
            print(f"[DateTool] 切换到上一年失败: {str(e)}")

    def next_year(self):
        """显示下一年"""
        try:
            print(f"[DateTool] 切换到下一年")
            self.current_display_date = self.current_display_date.addYears(1)
            # 获取该年份的节假日
            self.holiday_fetcher.fetch_holidays(self.current_display_date.year())
            self.update_calendar()
        except Exception as e:
            print(f"[DateTool] 切换到下一年失败: {str(e)}")

    # 待办事项相关方法
    def refresh_todo_list(self):
        """刷新待办事项列表，并更新日历上的小红点"""
        try:
            print(f"[DateTool] 刷新待办事项列表")
            self.todo_list.clear()
            todo_items = load_todo()

            for item in todo_items:
                if len(item) >= 3:  # 确保数据格式正确
                    date_str, content, status = item
                    list_item = QListWidgetItem(f"{date_str}: {content}")
                    if status == "1":  # 已完成
                        list_item.setFlags(list_item.flags() | Qt.ItemIsUserCheckable)
                        list_item.setCheckState(Qt.Checked)
                        list_item.setForeground(QColor(150, 150, 150))
                    else:  # 未完成
                        list_item.setFlags(list_item.flags() | Qt.ItemIsUserCheckable)
                        list_item.setCheckState(Qt.Unchecked)

                    self.todo_list.addItem(list_item)
                else:
                    print(f"[DateTool] 无效的待办事项格式: {item}")

            # 更新日历上的小红点
            if self.tabs.currentIndex() == 0:  # 如果当前在日历标签页
                self.update_calendar()
            print(f"[DateTool] 待办事项列表刷新完成，共 {len(todo_items)} 条")
        except Exception as e:
            print(f"[DateTool] 刷新待办事项列表失败: {str(e)}")

    def add_todo_item(self):
        """添加待办事项"""
        try:
            date_str = self.todo_date_selector.date().toString("yyyy-MM-dd")
            content = self.todo_content.text().strip()
            print(f"[DateTool] 尝试添加待办事项: {date_str} - {content}")

            if not content:
                QMessageBox.warning(self, "输入错误", "请输入待办事项内容")
                print(f"[DateTool] 待办事项内容为空，添加失败")
                return

            todo_list = load_todo()
            todo_list.append([date_str, content, "0"])  # 0表示未完成
            save_todo(todo_list)

            self.todo_content.clear()
            self.refresh_todo_list()
            print(f"[DateTool] 待办事项添加成功")
        except Exception as e:
            print(f"[DateTool] 添加待办事项失败: {str(e)}")
            QMessageBox.warning(self, "添加失败", f"无法添加待办事项: {str(e)}")

    def toggle_todo_status(self, item):
        """切换待办事项状态"""
        try:
            print(f"[DateTool] 切换待办事项状态")
            todo_list = load_todo()
            index = self.todo_list.row(item)

            if 0 <= index < len(todo_list) and len(todo_list[index]) >= 3:
                # 切换状态
                old_status = todo_list[index][2]
                new_status = "1" if old_status == "0" else "0"
                todo_list[index][2] = new_status
                save_todo(todo_list)
                print(f"[DateTool] 待办事项状态已切换: {old_status} -> {new_status}")
                self.refresh_todo_list()
        except Exception as e:
            print(f"[DateTool] 切换待办事项状态失败: {str(e)}")

    def delete_todo_item(self):
        """删除所有选中的待办事项"""
        try:
            selected_items = self.todo_list.selectedItems()
            if not selected_items:
                QMessageBox.warning(self, "选择错误", "请先选择要删除的待办事项")
                print(f"[DateTool] 未选择待办事项，删除失败")
                return

            # 获取所有选中项的索引并从大到小排序（避免删除时索引变化）
            indices = sorted([self.todo_list.row(item) for item in selected_items], reverse=True)

            todo_list = load_todo()

            deleted_count = 0
            for index in indices:
                if 0 <= index < len(todo_list):
                    deleted_item = todo_list.pop(index)
                    deleted_count += 1
                    print(f"[DateTool] 已删除待办事项: {deleted_item}")

            save_todo(todo_list)
            print(f"[DateTool] 共删除 {deleted_count} 条待办事项")
            self.refresh_todo_list()
        except Exception as e:
            print(f"[DateTool] 删除待办事项失败: {str(e)}")
            QMessageBox.warning(self, "删除失败", f"无法删除待办事项: {str(e)}")

    def clear_completed_todo(self):
        """清空已完成的待办事项"""
        try:
            print(f"[DateTool] 清空已完成的待办事项")
            todo_list = load_todo()
            completed_count = len([item for item in todo_list if len(item) >= 3 and item[2] == "1"])
            # 保留未完成的
            remaining = [item for item in todo_list if len(item) >= 3 and item[2] == "0"]
            save_todo(remaining)
            print(f"[DateTool] 已清空 {completed_count} 条已完成的待办事项")
            self.refresh_todo_list()
        except Exception as e:
            print(f"[DateTool] 清空已完成待办事项失败: {str(e)}")
            QMessageBox.warning(self, "清空失败", f"无法清空已完成待办事项: {str(e)}")

    def closeEvent(self, event):
        """窗口关闭时确保线程正确终止"""
        try:
            print(f"[DateTool] 程序关闭中...")
            if self.weather_fetcher and self.weather_fetcher.isRunning():
                self.weather_fetcher.stop()
                self.weather_fetcher.wait()
            event.accept()
            print(f"[DateTool] 程序已关闭")
        except Exception as e:
            print(f"[DateTool] 关闭程序时出错: {str(e)}")
            event.accept()


if __name__ == "__main__":
    try:
        print(f"[Main] 程序启动")


        # 设置PyQt5的异常处理
        def handle_exception(exc_type, exc_value, exc_traceback):
            print(f"[Main] 未捕获的异常: {exc_type} {exc_value}")
            import traceback
            traceback.print_tb(exc_traceback)


        sys.excepthook = handle_exception

        app = QApplication(sys.argv)
        window = DateTool()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(f"[Main] 程序启动失败: {str(e)}")
        sys.exit(1)
