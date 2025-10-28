# AstroCalendar API 文档

本文档提供了AstroCalendar项目中核心模块和类的详细API说明，帮助开发者了解如何使用这些功能模块。

## 目录

1. [AstroCalculate 模块](#astrocaculate-模块)
2. [AstroChart 模块](#astrochart-模块)
3. [AstroCalendar 模块](#astrocalendar-模块)

## AstroCalculate 模块

### AstroCalculator 类

天文计算器类，用于计算星体位置、宫位等数据。

#### 初始化

```python
def __init__(self, lat=34.6197, lon=112.454, timezone='Asia/Shanghai', 
             house_system='Placidus', aspect_orb=3.0):
    """
    初始化天文计算器
    
    参数:
    lat: 纬度（度），默认值为中国河南省洛阳市纬度
    lon: 经度（度），默认值为中国河南省洛阳市经度
    timezone: 时区字符串，默认值为'Asia/Shanghai'
    house_system: 宫位系统，默认为'Placidus'
    aspect_orb: 相位容许度（度），默认值为3.0
    """
```

#### 方法

##### calculate_chart

```python
def calculate_chart(self, time_str):
    """
    计算单个星盘数据
    
    参数:
    time_str: 时间字符串，格式为'YYYY-MM-DD HH:MM'
    
    返回:
    符合AstroChart要求的星盘数据字典，包含planets、houses、ascendant和midheaven字段
    """
```

##### calculate_transit_chart

```python
def calculate_transit_chart(self, radix_time_str, transit_time_str):
    """
    计算行运盘数据（本命盘 + 行运盘）
    
    参数:
    radix_time_str: 本命盘时间字符串，格式为'YYYY-MM-DD HH:MM'
    transit_time_str: 行运盘时间字符串，格式为'YYYY-MM-DD HH:MM'
    
    返回:
    元组 (本命盘数据, 行运盘数据)，两者都符合AstroChart要求的格式
    """
```

##### calculate_positions

```python
def calculate_positions(self, dt):
    """
    计算指定时间的天体位置
    
    参数:
    dt: astropy.time.Time 对象
    
    返回:
    包含行星位置和逆行状态的列表
    """
```

##### calculate_houses

```python
def calculate_houses(self, dt):
    """
    计算宫位
    
    参数:
    dt: astropy.time.Time 对象
    
    返回:
    包含宫位信息的字典，以及上升点和中天位置
    """
```

##### update_location

```python
def update_location(self, lat, lon):
    """
    更新计算位置
    
    参数:
    lat: 新的纬度（度）
    lon: 新的经度（度）
    """
```

##### update_house_system

```python
def update_house_system(self, house_system):
    """
    更新宫位系统
    
    参数:
    house_system: 新的宫位系统名称（支持'Placidus'、'Koch'、'Equal'等）
    """
```

### 支持的宫位系统

| 英文名称 | 中文名称 | 代码 |
|---------|---------|------|
| Placidus | 普拉西度宫位制 | P |
| Koch | 科赫宫位制 | K |
| Equal | 等宫制 | E |
| Whole | 整宫制 | W |
| Topocentric | 地心宫位制 | T |
| Campanus | 康帕努斯宫位制 | C |
| Regiomontanus | 雷吉蒙塔努斯宫位制 | R |

## AstroChart 模块

### AstroChart 类

天象图表组件类，用于绘制星盘和行运盘。

#### 初始化

```python
def __init__(self, radix_data=None, transit_data=None, parent=None):
    """
    初始化星盘图表组件
    
    参数:
    radix_data: 本命盘数据字典，包含行星、宫位等信息
    transit_data: 行运盘数据字典，包含行运行星信息
    parent: 父控件
    """
```

#### 方法

##### set_data

```python
def set_data(self, radix_data=None, transit_data=None):
    """
    更新星盘数据
    
    参数:
    radix_data: 本命盘数据字典
    transit_data: 行运盘数据字典
    """
```

##### set_aspect_settings

```python
def set_aspect_settings(self, enabled=True, orb=3.0):
    """
    设置相位显示参数
    
    参数:
    enabled: 是否显示相位
    orb: 相位容许度（度）
    """
```

### 星盘数据格式

#### 完整星盘数据（本命盘）

```python
{
    "planets": [
        {
            "name": "太阳",       # 行星名称（中文）
            "longitude": 120.5,  # 黄道经度（度）
            "retrograde": False  # 是否逆行
        },
        # 更多行星...
    ],
    "houses": [
        {
            "number": 1,         # 宫位序号
            "longitude": 30.2    # 宫头位置（度）
        },
        # 更多宫位...
    ],
    "ascendant": 30.2,     # 上升点位置（度）
    "midheaven": 120.5    # 中天位置（度）
}
```

#### 行运盘数据

```python
{
    "planets": [
        {
            "name": "太阳",       # 行星名称（中文）
            "longitude": 125.3,  # 黄道经度（度）
            "retrograde": False  # 是否逆行
        },
        # 更多行星...
    ]
}
```

## AstroCalendar 模块

### HolidayManager 类

节假日管理类，负责获取和缓存节假日信息。

#### 初始化

```python
def __init__(self):
    """
    初始化节假日管理器
    """
```

#### 方法

##### set_callback

```python
def set_callback(self, callback):
    """
    设置数据更新后的回调函数
    
    参数:
    callback: 回调函数，当节假日数据更新时调用
    """
```

##### get_holiday

```python
def get_holiday(self, year: int, month: int, day: int) -> Optional[str]:
    """
    获取指定日期的节假日
    
    参数:
    year: 年份
    month: 月份
    day: 日期
    
    返回:
    节假日名称，如果不是节假日则返回None
    """
```

### 工具函数

#### is_leap_year

```python
def is_leap_year(year: int) -> bool:
    """
    判断是否为闰年
    
    参数:
    year: 年份
    
    返回:
    是否为闰年
    """
```

#### format_date

```python
def format_date(year: int, month: int, day: int) -> str:
    """
    格式化日期为字符串
    
    参数:
    year: 年份
    month: 月份
    day: 日期
    
    返回:
    格式化的日期字符串，格式为'YYYY-MM-DD'
    """
```

#### get_lunar_info

```python
def get_lunar_info(year: int, month: int, day: int) -> Optional[LunarInfo]:
    """
    获取指定日期的农历信息
    
    参数:
    year: 公历年
    month: 公历月
    day: 公历日
    
    返回:
    LunarInfo对象，包含农历月份、日期、中文名称等信息
    """
```

### LunarInfo 数据类

```python
@dataclass
class LunarInfo:
    """农历信息数据类"""
    month: int         # 农历月份
    day: int           # 农历日期
    month_name: str    # 农历月份中文名称
    day_name: str      # 农历日期中文名称
    is_first_day: bool # 是否为初一
```

## 使用示例

### 1. 基本星盘计算与绘制

```python
# 导入所需模块
from AstroCalculate import AstroCalculator
from AstroChart import AstroChart
from PyQt5.QtWidgets import QApplication, QMainWindow
import sys

# 初始化计算器
calculator = AstroCalculator(lat=39.9042, lon=116.4074, house_system='Placidus')

# 计算星盘数据
chart_data = calculator.calculate_chart('2000-01-01 12:00')

# 创建应用和窗口
app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle("AstroChart 示例")
window.resize(800, 800)

# 创建星盘图表并设置数据
chart = AstroChart(chart_data)
window.setCentralWidget(chart)

# 显示窗口
window.show()
sys.exit(app.exec_())
```

### 2. 行运盘计算与显示

```python
# 导入所需模块
from AstroCalculate import AstroCalculator
from AstroChart import AstroChart
from PyQt5.QtWidgets import QApplication, QMainWindow
import sys

# 初始化计算器
calculator = AstroCalculator()

# 计算行运盘（本命盘+行运盘）
radix_data, transit_data = calculator.calculate_transit_chart(
    '1990-01-01 12:00',  # 本命盘时间
    '2024-01-01 12:00'   # 行运盘时间
)

# 创建应用和窗口
app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle("行运盘示例")
window.resize(800, 800)

# 创建行运盘图表
chart = AstroChart(radix_data, transit_data)
# 设置相位显示
chart.set_aspect_settings(enabled=True, orb=5.0)
window.setCentralWidget(chart)

# 显示窗口
window.show()
sys.exit(app.exec_())
```

### 3. 动态更新星盘数据

```python
# 在已有的AstroChart实例上动态更新数据

# 更新位置
calculator.update_location(lat=23.1291, lon=113.2644)  # 广州坐标

# 重新计算星盘
new_chart_data = calculator.calculate_chart('2000-01-01 12:00')

# 更新图表显示
chart.set_data(new_chart_data)
```

## 错误处理

所有公共方法都包含基本的错误处理机制。当计算出错时，会记录错误日志并返回默认数据或引发异常：

- 天文计算错误：返回模拟数据以防止程序崩溃
- 参数错误：引发ValueError异常
- 网络请求错误：自动重试或使用本地缓存数据

建议在调用这些方法时添加适当的try-except块，以更好地处理可能的异常情况。